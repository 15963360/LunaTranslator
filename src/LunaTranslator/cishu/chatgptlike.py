from myutils.utils import (
    APIType,
    common_list_models,
    common_create_gemini_request,
    common_create_gpt_data,
    dynamiccishuname,
)
import NativeUtils
import re
from myutils.proxy import getproxy
from myutils.config import globalconfig
from cishu.cishubase import cishubase
from translator.gptcommon import (
    createheaders,
    stream_event_parser,
    parseresponsegemini,
    parseresponseclaude,
)
from gui.customparams import customparams, getcustombodyheaders
from language import Languages
from qtsymbols import *
from gui.usefulwidget import SuperCombo
from html.parser import HTMLParser
from html import unescape
from traceback import print_exc
import gobject
import threading


def list_models(typename, regist):
    return common_list_models(
        getproxy(("cishu", typename)),
        APIType(regist["API接口地址"]()),
        regist["SECRET_KEY"]().split("|")[0],
    )


class _HTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self._parts = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        elif tag in ("br", "p", "div", "tr", "li", "h1", "h2", "h3", "h4", "h5", "h6"):
            self._parts.append("\n")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        elif tag in ("p", "div", "tr", "li", "h1", "h2", "h3", "h4", "h5", "h6"):
            self._parts.append("\n")

    def handle_data(self, data):
        if not self._skip:
            self._parts.append(data)

    def handle_entityref(self, name):
        if not self._skip:
            self._parts.append(unescape("&%s;" % name))

    def handle_charref(self, name):
        if not self._skip:
            self._parts.append(unescape("&#%s;" % name))

    def text(self):
        return "".join(self._parts)


def html_to_plain_text(html: str) -> str:
    if not html:
        return ""
    parser = _HTMLTextExtractor()
    try:
        parser.feed(html)
        parser.close()
    except:
        print_exc()
        return re.sub(r"<[^>]+>", "", html)
    text = unescape(parser.text())
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _enabled_ref_dicts(self_id="chatgptlike"):
    ids = []
    names = []
    seen = set()
    ordered = list(globalconfig.get("cishuvisrank") or [])
    for k in list(globalconfig.get("cishu") or {}):
        if k not in ordered:
            ordered.append(k)
    for k in ordered:
        if k == self_id or k in seen:
            continue
        info = globalconfig["cishu"].get(k)
        if not info or not info.get("use"):
            continue
        base = getattr(gobject, "base", None)
        loaded = getattr(base, "cishus", None) if base is not None else None
        if loaded is not None and k not in loaded:
            continue
        seen.add(k)
        ids.append(k)
        names.append(dynamiccishuname(k))
    return names, ids


class ref_dict_combo(QWidget):
    def __init__(self, dd: dict, key="ref_dict"):
        super().__init__()
        self._key = key
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.combo = SuperCombo()
        names, ids = _enabled_ref_dicts()
        if not names:
            names, ids = ["无可用辞书"], [""]
        self.combo.addItems(names, ids)
        current = dd.get(key, "")
        if current in ids:
            self.combo.setCurrentData(current)
        lay.addWidget(self.combo)

    def updateValues(self):
        return {self._key: self.combo.getCurrentData() or ""}


_ref_query_guard = threading.local()

_ctxpromptdefault = "The user message may include several sentences that appeared before the current sentence, provided as context. The context sentences are for reference only: use them to determine which meaning of the word is appropriate in this situation, but do not translate or explain the context sentences themselves."


def checkchatgptlike(dd: dict):
    errs = []
    if dd.get("use_user_user_prompt"):
        prompt = dd.get("user_user_prompt_1", "")
        miss = [t for t in ("{word}", "{sentence}") if t not in prompt]
        if miss:
            errs.append("自定义_user message 缺少引用: " + " ".join(miss))
        if dd.get("use_ref_dict") and "{dict}" not in prompt:
            errs.append("已启用「同时查询辞书」，但自定义_user message 缺少引用 {dict}")
        if dd.get("附带前文句子数", 0) > 0 and "{context}" not in prompt:
            errs.append("已启用「附带前文句子数」，但自定义_user message 缺少引用 {context}")
    return errs


class chatgptlike(cishubase):
    use_github_md_css = True
    backgroundparser = 'document.querySelector("#luna_dict_internal_view article").style.backgroundColor="rgba(0,0,0,0)"'

    def init(self):
        self.maybeuse = {}

    def langmap(self):
        return Languages.createenglishlangmap()

    def result_cache_key(self, word, sentence=None):
        __ = {}
        __.update(self.rawconfig)
        if "modellistcache" in __:
            __.pop("modellistcache")
        refkey = None
        if self.config.get("use_ref_dict"):
            dict_id = self.config.get("ref_dict") or ""
            cishu = getattr(getattr(gobject, "base", None), "cishus", {}).get(dict_id)
            if cishu:
                try:
                    refkey = cishu.result_cache_key(word, sentence)
                except:
                    print_exc()
        return (word, sentence, str(__), refkey)

    def _gptlike_createsys(self, usekey, tempk):
        default = "You are a professional dictionary assistant whose task is to help users search for information such as the meaning, pronunciation (kana reading and pitch accent), etymology, synonyms, antonyms, and example sentences of Japanese words. \nYou should provide in-depth information or simple definitions according to user needs. You should reply in Simplified Chinese.\nThe user may provide the sentence in which the word is located. If the user provides the sentence in which the word is located, the semantics of the word in the sentence should also be analyzed.\nThe user may also provide dictionary reference text. If provided, use it as the primary reference for pronunciation, pitch accent, and definitions, but it may be incomplete or incorrect, so do not follow it blindly."
        template = self.config[tempk] if self.config[usekey] else None
        template = template if template else default
        template = self.smartparselangprompt(template)
        return template

    def _gptlike_createctxsys(self):
        if not self.config.get("附带前文句子数", 0):
            return None
        template = (
            self.config.get("ctx_prompt", "")
            if self.config.get("use_ctx_prompt", True)
            else None
        )
        template = template if template else _ctxpromptdefault
        return self.smartparselangprompt(template)

    def _get_prev_sentences(self, n, sentence):
        if n <= 0:
            return []
        try:
            texts = [_.text for _ in gobject.base.history.record.values()]
        except:
            print_exc()
            return []
        idx = len(texts) - 1
        if sentence:
            s = sentence.strip()
            for i in range(len(texts) - 1, -1, -1):
                if texts[i].strip() == s:
                    idx = i
                    break
        outs = []
        for i in range(idx - 1, -1, -1):
            t = texts[i].strip()
            if t and t not in outs:
                outs.append(t)
            if len(outs) >= n:
                break
        return outs[::-1]

    def _gptlike_createquery(self, query, sentence, usekey, tempk, dictref=None, contexts=None):
        user_prompt = (
            self.config.get(tempk, "") if self.config.get(usekey, False) else ""
        )
        user_prompt = user_prompt.lstrip()
        if "{word}" not in user_prompt:
            user_prompt += "{word}"
        user_prompt = user_prompt.replace("{word}", query)
        if contexts:
            if "{context}" not in user_prompt:
                user_prompt = "context:\n{context}\n\n" + user_prompt
            user_prompt = user_prompt.replace("{context}", "\n".join(contexts))
        else:
            user_prompt = user_prompt.replace("{context}", "")
        if sentence:
            if "{sentence}" not in user_prompt:
                user_prompt = "sentence: {sentence}\n" + user_prompt
            user_prompt = user_prompt.replace("{sentence}", sentence)
        if dictref:
            if "{dict}" not in user_prompt:
                user_prompt += "\n\ndictionary reference:\n{dict}"
            user_prompt = user_prompt.replace("{dict}", dictref)
        else:
            user_prompt = user_prompt.replace("{dict}", "")
        return user_prompt

    def _query_ref_dict(self, word, sentence=None):
        if getattr(_ref_query_guard, "busy", False):
            return None
        if not self.config.get("use_ref_dict"):
            return None
        dict_id = self.config.get("ref_dict") or ""
        if not dict_id or dict_id == self.typename:
            return None
        cishu = getattr(getattr(gobject, "base", None), "cishus", {}).get(dict_id)
        if not cishu:
            return None
        _ref_query_guard.busy = True
        try:
            ret = []
            ev = threading.Event()

            def cb(result):
                ret.append(result)
                ev.set()

            cishu.safesearch(cb, word, sentence)
            if not ev.wait(30):
                return None
            res = ret[0] if ret else None
        except:
            print_exc()
            return None
        finally:
            _ref_query_guard.busy = False
        if not res or isinstance(res, Exception):
            return None
        text = html_to_plain_text(res)
        if not text:
            return None
        if len(text) > 8000:
            text = text[:8000] + "\n..."
        return text

    def _wrap_gpt_result(self, resp, think="", include_think=True):
        """结果后处理（search 的流式中间态与最终结果共用）：think 折叠
        块 + markdown 转 html；include_think=False 时剥离思考块。"""
        m = re.match(r"^\s*<think>([\s\S]*?)</think>\s*", resp)
        if m:
            think = (think + m.group(1)) if think else m.group(1)
            resp = resp[m.end() :]
        html = NativeUtils.Markdown2Html(resp)
        if include_think and think:
            html = (
                '<details style="border:2px solid"><summary style="text-align:center;background-color:pink;">Thinking</summary>{}</details>'.format(
                    NativeUtils.Markdown2Html(think)
                )
                + html
            )
        return html

    def _stream_request(self, apitype: APIType, sysprompt, query, extrabody, extraheader):
        """流式请求（三种 API 类型；强制 stream）"""
        headers = createheaders(
            apitype,
            self.multiapikeycurrent["SECRET_KEY"],
            self.maybeuse,
            self.proxy,
            extraheader,
        )
        if apitype == APIType.gemini:
            return common_create_gemini_request(
                self.proxysession,
                dict(self.config, **{"流式输出": True}),
                self.multiapikeycurrent["SECRET_KEY"],
                sysprompt,
                [{"role": "user", "parts": [{"text": query}]}],
                extraheader,
                extrabody,
                apitype,
            )
        if apitype == APIType.claude:
            message = [{"role": "user", "content": query}]
            data = dict(
                model=self.config["model"],
                messages=message,
                system=sysprompt,
                stream=True,
            )
            if self.config.get("max_tokens_use", self.config.get("max_tokens.use", False)):
                data["max_tokens"] = self.config["max_tokens"]
            if self.config.get("Temperature.use", True):
                data.update(temperature=self.config["Temperature"])
            data.update(extrabody)
            headers.update(extraheader)
            return self.proxysession.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=data,
                stream=True,
            )
        message = [{"role": "system", "content": sysprompt}]
        message.append({"role": "user", "content": query})
        _json = common_create_gpt_data(
            dict(self.config, **{"流式输出": True}), message, extrabody, apitype
        )
        return self.proxysession.post(
            apitype.finalurl(), headers=headers, json=_json, stream=True
        )

    def search(self, word, sentence=None):
        """流式查词：每个 delta 即 yield 当前累积的中间态。生成器自然
        结束即完成，最终结果=最后一个中间态（safesearch 只把最终结果
        落缓存/导出）。"""
        n = self.config.get("附带前文句子数", 0)
        contexts = self._get_prev_sentences(n, sentence) if n else []
        dictref = self._query_ref_dict(word, sentence)
        extrabody, extraheader = getcustombodyheaders(
            self.config.get("customparams"), **locals()
        )
        query = self._gptlike_createquery(
            word,
            sentence,
            "use_user_user_prompt",
            "user_user_prompt_1",
            dictref,
            contexts,
        )
        sysprompt = self._gptlike_createsys("使用自定义promt", "自定义promt")
        ctxsys = self._gptlike_createctxsys()
        if ctxsys:
            sysprompt = sysprompt + "\n" + ctxsys
        apitype = APIType(self.config["API接口地址"])
        response = self._stream_request(
            apitype, sysprompt, query, extrabody, extraheader
        )
        think = ""
        acc = ""
        no_save_thinking = self.config.get("no_save_thinking", False)
        if apitype == APIType.gemini:
            # parseresponsegemini 已滤 thought 部分
            for delta in parseresponsegemini(response, False):
                acc += delta
                yield self._wrap_gpt_result(acc)
        elif apitype == APIType.claude:
            for delta in parseresponseclaude(response):
                acc += delta
                yield self._wrap_gpt_result(acc)
        else:
            for json_data in stream_event_parser(response):
                try:
                    # 流式末尾仅含 usage 的数据包 choices 为空列表，直接跳过
                    if not json_data.get("choices"):
                        continue
                    delta = json_data["choices"][0].get("delta") or {}
                    msg = delta.get("content")
                    reasoning = delta.get("reasoning_content") or delta.get("reasoning")
                    if reasoning:
                        think += reasoning
                    elif msg:
                        acc += msg
                    else:
                        continue
                    yield self._wrap_gpt_result(acc, think)
                except:
                    raise Exception(json_data)
        if no_save_thinking:
            return self._wrap_gpt_result(acc, "", include_think=False)


Cishu = chatgptlike

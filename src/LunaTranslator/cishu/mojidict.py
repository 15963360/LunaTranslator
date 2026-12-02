import re, uuid, threading
from traceback import print_exc
from cishu.cishubase import cishubase
from myutils.commonbase import proxysession
from myutils.qrcodegen import Ecc, make_qr_matrix

try:
    from qtsymbols import *
    from gui.dynalang import LDialog, LLabel, LPushButton
except ImportError:
    QWidget = object
    LDialog = object
    LLabel = object
    LPushButton = object
    pyqtSignal = lambda *a, **kw: None

style = r"""
<style>
    .cloud-result p{
    --color-grey: #dcdfe6;
    --color-grey-secondary: #8b8787;
    --color-grey-third: #acacac;
    --color-grey-fourth: #e4e4e4;
    --color-grey-fifth: #d8d8d8;
    --color-grey-sixth: #d1d1d1;
    --color-black-primary: #606266;
    --color-primary: #ff5252;
    --bg-primary: #ff3a3a;
    --border-bar: #e7e7e7;
    --color-blue-description: #46a3f4;
    --bg-switch-core-active: #ff5252;
    --bg-scrollbar: hsla(0,0%,67%,.5);
    --input-split: #ececec;
    --filter-icon: invert(0);
    --content-color: #3a3a3a;
    --color: #3d454c;
    --color-desc: #8b8787;
    --color-secondary: #5a5e66;
    --bg: #f8f8f8;
    --bg-secondary: #fff;
    --bg-third: #f1f1f1;
    --bg-fourth: #fff;
    --bg-fifth: #fff5f5;
    --bg-sixth: #d8d8d8;
    --bg-seventh: #f8f8f8;
    --bg-icon: #e4e4e4;
    --bg-hover-primary: #ff3a3a;
    --border-color: #dcdfe6;
    --border-color-primary: #ffcbcb;
    --border-color-secondary: #ffb7b7;
    --border-color-third: #ececec;
    --btn-border: #ffcbcb;
    --btn-primary-secondary: #ffd8d8;
    --btn-color: #ff3a3a;
    --btn-bg: #fff5f5;
    --folder: #ffe88c;
    --border: #ececec;
    --hr: #d8d8d8;
    --bg-input: #f9f9f9;
    --border-input: #dfdfdf;
    --hover-color: rgba(0,0,0,.04);
    --border-btn-basic: #ff3a3a;
    --color-slider: #ececec;
    --bg-tag: rgba(0,0,0,.04);
    --bg-card-hover: #fff;
    --bg-image: #ececec;
    --search-input-border: #3b3b3b;
    --boxshadow-search: #ececec;
    --bg-search-input: #fff;
    --bg-setting-card: #fff;
    --bg-slider: #f8f8f8;
    --bg-slider-active: #fff;
    --bg-switch: #f8f8f8;
    --bg-switch-core: #ececec;
    --border-tag: #acacac;
    --bg-article-translation: rgba(0,0,0,.02);
    --content-hover-bg: #ffcbcb;
    --bg-radio: #ff5252;
    --radio-color: #fff;
    --bg-chunk-yellow: #fae6b8;
    --bg-chunk-blue: #ececec;
    --bg-chunk-gray: #ececec;
    --bg-chunk-orange: #fae6b8;
    --border-chunk-color-gray: #ccc;
    --border-chunk-color-orange: #ffc84a;
    --content-color-analysis: #3a3a3a;
    --color-gray: #8b8787;
    --bg-radio-second: #1c1c1e;
    font-family: -apple-system,PingFangSC-Regular,AlibabaPuHuiTi,Microsoft Yahei,黑体,BlinkMacSystemFont,Segoe UI,Roboto,Oxygen,Ubuntu,Cantarell,Open Sans,Helvetica Neue,sans-serif;
    line-height: 1.4;
    text-align: justify;
    word-break: break-all;
    color: var(--color);
    font-size: 14px;
    white-space: normal;
    box-sizing: border-box;
    margin: 0 0 6px;
    }
    .cloud-result .type{
    --color-grey: #dcdfe6;
    --color-grey-secondary: #8b8787;
    --color-grey-third: #acacac;
    --color-grey-fourth: #e4e4e4;
    --color-grey-fifth: #d8d8d8;
    --color-grey-sixth: #d1d1d1;
    --color-black-primary: #606266;
    --color-primary: #ff5252;
    --bg-primary: #ff3a3a;
    --border-bar: #e7e7e7;
    --color-blue-description: #46a3f4;
    --bg-switch-core-active: #ff5252;
    --bg-scrollbar: hsla(0,0%,67%,.5);
    --input-split: #ececec;
    --filter-icon: invert(0);
    --content-color: #3a3a3a;
    --color: #3d454c;
    --color-desc: #8b8787;
    --color-secondary: #5a5e66;
    --bg: #f8f8f8;
    --bg-secondary: #fff;
    --bg-third: #f1f1f1;
    --bg-fourth: #fff;
    --bg-fifth: #fff5f5;
    --bg-sixth: #d8d8d8;
    --bg-seventh: #f8f8f8;
    --bg-icon: #e4e4e4;
    --bg-hover-primary: #ff3a3a;
    --border-color: #dcdfe6;
    --border-color-primary: #ffcbcb;
    --border-color-secondary: #ffb7b7;
    --border-color-third: #ececec;
    --btn-border: #ffcbcb;
    --btn-primary-secondary: #ffd8d8;
    --btn-color: #ff3a3a;
    --btn-bg: #fff5f5;
    --folder: #ffe88c;
    --border: #ececec;
    --hr: #d8d8d8;
    --bg-input: #f9f9f9;
    --border-input: #dfdfdf;
    --hover-color: rgba(0,0,0,.04);
    --border-btn-basic: #ff3a3a;
    --color-slider: #ececec;
    --bg-tag: rgba(0,0,0,.04);
    --bg-card-hover: #fff;
    --bg-image: #ececec;
    --search-input-border: #3b3b3b;
    --boxshadow-search: #ececec;
    --bg-search-input: #fff;
    --bg-setting-card: #fff;
    --bg-slider: #f8f8f8;
    --bg-slider-active: #fff;
    --bg-switch: #f8f8f8;
    --bg-switch-core: #ececec;
    --border-tag: #acacac;
    --bg-article-translation: rgba(0,0,0,.02);
    --content-hover-bg: #ffcbcb;
    --bg-radio: #ff5252;
    --radio-color: #fff;
    --bg-chunk-yellow: #fae6b8;
    --bg-chunk-blue: #ececec;
    --bg-chunk-gray: #ececec;
    --bg-chunk-orange: #fae6b8;
    --border-chunk-color-gray: #ccc;
    --border-chunk-color-orange: #ffc84a;
    --content-color-analysis: #3a3a3a;
    --color-gray: #8b8787;
    --bg-radio-second: #1c1c1e;
    font-family: -apple-system,PingFangSC-Regular,AlibabaPuHuiTi,Microsoft Yahei,黑体,BlinkMacSystemFont,Segoe UI,Roboto,Oxygen,Ubuntu,Cantarell,Open Sans,Helvetica Neue,sans-serif;
    line-height: 1.4;
    text-align: justify;
    word-break: break-all;
    color: var(--color);
    font-size: 14px;
    white-space: normal;
    box-sizing: border-box;
    margin: 0 0 6px;
    }
    .cloud-result .detail{
    --color-grey: #dcdfe6;
    --color-grey-secondary: #8b8787;
    --color-grey-third: #acacac;
    --color-grey-fourth: #e4e4e4;
    --color-grey-fifth: #d8d8d8;
    --color-grey-sixth: #d1d1d1;
    --color-black-primary: #606266;
    --color-primary: #ff5252;
    --bg-primary: #ff3a3a;
    --border-bar: #e7e7e7;
    --color-blue-description: #46a3f4;
    --bg-switch-core-active: #ff5252;
    --bg-scrollbar: hsla(0,0%,67%,.5);
    --input-split: #ececec;
    --filter-icon: invert(0);
    --content-color: #3a3a3a;
    --color: #3d454c;
    --color-desc: #8b8787;
    --color-secondary: #5a5e66;
    --bg: #f8f8f8;
    --bg-secondary: #fff;
    --bg-third: #f1f1f1;
    --bg-fourth: #fff;
    --bg-fifth: #fff5f5;
    --bg-sixth: #d8d8d8;
    --bg-seventh: #f8f8f8;
    --bg-icon: #e4e4e4;
    --bg-hover-primary: #ff3a3a;
    --border-color: #dcdfe6;
    --border-color-primary: #ffcbcb;
    --border-color-secondary: #ffb7b7;
    --border-color-third: #ececec;
    --btn-border: #ffcbcb;
    --btn-primary-secondary: #ffd8d8;
    --btn-color: #ff3a3a;
    --btn-bg: #fff5f5;
    --folder: #ffe88c;
    --border: #ececec;
    --hr: #d8d8d8;
    --bg-input: #f9f9f9;
    --border-input: #dfdfdf;
    --hover-color: rgba(0,0,0,.04);
    --border-btn-basic: #ff3a3a;
    --color-slider: #ececec;
    --bg-tag: rgba(0,0,0,.04);
    --bg-card-hover: #fff;
    --bg-image: #ececec;
    --search-input-border: #3b3b3b;
    --boxshadow-search: #ececec;
    --bg-search-input: #fff;
    --bg-setting-card: #fff;
    --bg-slider: #f8f8f8;
    --bg-slider-active: #fff;
    --bg-switch: #f8f8f8;
    --bg-switch-core: #ececec;
    --border-tag: #acacac;
    --bg-article-translation: rgba(0,0,0,.02);
    --content-hover-bg: #ffcbcb;
    --bg-radio: #ff5252;
    --radio-color: #fff;
    --bg-chunk-yellow: #fae6b8;
    --bg-chunk-blue: #ececec;
    --bg-chunk-gray: #ececec;
    --bg-chunk-orange: #fae6b8;
    --border-chunk-color-gray: #ccc;
    --border-chunk-color-orange: #ffc84a;
    --content-color-analysis: #3a3a3a;
    --color-gray: #8b8787;
    --bg-radio-second: #1c1c1e;
    font-family: -apple-system,PingFangSC-Regular,AlibabaPuHuiTi,Microsoft Yahei,黑体,BlinkMacSystemFont,Segoe UI,Roboto,Oxygen,Ubuntu,Cantarell,Open Sans,Helvetica Neue,sans-serif;
    line-height: 1.4;
    text-align: justify;
    word-break: break-all;
    color: var(--color);
    font-size: 14px;
    white-space: normal;
    box-sizing: border-box;
    margin: 0;
    }
    .cloud-result .spell{
    --color-grey: #dcdfe6;
    --color-grey-secondary: #8b8787;
    --color-grey-third: #acacac;
    --color-grey-fourth: #e4e4e4;
    --color-grey-fifth: #d8d8d8;
    --color-grey-sixth: #d1d1d1;
    --color-black-primary: #606266;
    --color-primary: #ff5252;
    --bg-primary: #ff3a3a;
    --border-bar: #e7e7e7;
    --color-blue-description: #46a3f4;
    --bg-switch-core-active: #ff5252;
    --bg-scrollbar: hsla(0,0%,67%,.5);
    --input-split: #ececec;
    --filter-icon: invert(0);
    --content-color: #3a3a3a;
    --color: #3d454c;
    --color-desc: #8b8787;
    --color-secondary: #5a5e66;
    --bg: #f8f8f8;
    --bg-secondary: #fff;
    --bg-third: #f1f1f1;
    --bg-fourth: #fff;
    --bg-fifth: #fff5f5;
    --bg-sixth: #d8d8d8;
    --bg-seventh: #f8f8f8;
    --bg-icon: #e4e4e4;
    --bg-hover-primary: #ff3a3a;
    --border-color: #dcdfe6;
    --border-color-primary: #ffcbcb;
    --border-color-secondary: #ffb7b7;
    --border-color-third: #ececec;
    --btn-border: #ffcbcb;
    --btn-primary-secondary: #ffd8d8;
    --btn-color: #ff3a3a;
    --btn-bg: #fff5f5;
    --folder: #ffe88c;
    --border: #ececec;
    --hr: #d8d8d8;
    --bg-input: #f9f9f9;
    --border-input: #dfdfdf;
    --hover-color: rgba(0,0,0,.04);
    --border-btn-basic: #ff3a3a;
    --color-slider: #ececec;
    --bg-tag: rgba(0,0,0,.04);
    --bg-card-hover: #fff;
    --bg-image: #ececec;
    --search-input-border: #3b3b3b;
    --boxshadow-search: #ececec;
    --bg-search-input: #fff;
    --bg-setting-card: #fff;
    --bg-slider: #f8f8f8;
    --bg-slider-active: #fff;
    --bg-switch: #f8f8f8;
    --bg-switch-core: #ececec;
    --border-tag: #acacac;
    --bg-article-translation: rgba(0,0,0,.02);
    --content-hover-bg: #ffcbcb;
    --bg-radio: #ff5252;
    --radio-color: #fff;
    --bg-chunk-yellow: #fae6b8;
    --bg-chunk-blue: #ececec;
    --bg-chunk-gray: #ececec;
    --bg-chunk-orange: #fae6b8;
    --border-chunk-color-gray: #ccc;
    --border-chunk-color-orange: #ffc84a;
    --content-color-analysis: #3a3a3a;
    --color-gray: #8b8787;
    --bg-radio-second: #1c1c1e;
    font-family: -apple-system,PingFangSC-Regular,AlibabaPuHuiTi,Microsoft Yahei,黑体,BlinkMacSystemFont,Segoe UI,Roboto,Oxygen,Ubuntu,Cantarell,Open Sans,Helvetica Neue,sans-serif;
    line-height: 1.4;
    text-align: justify;
    word-break: break-all;
    color: var(--color);
    white-space: normal;
    box-sizing: border-box;
    margin: 0;
    align-items: center;
    display: flex;
    flex-direction: row;
    margin-bottom: 12px;
    font-size: 18px;
    }
    .cloud-result .spell span{
    --color-grey: #dcdfe6;
    --color-grey-secondary: #8b8787;
    --color-grey-third: #acacac;
    --color-grey-fourth: #e4e4e4;
    --color-grey-fifth: #d8d8d8;
    --color-grey-sixth: #d1d1d1;
    --color-black-primary: #606266;
    --color-primary: #ff5252;
    --bg-primary: #ff3a3a;
    --border-bar: #e7e7e7;
    --color-blue-description: #46a3f4;
    --bg-switch-core-active: #ff5252;
    --bg-scrollbar: hsla(0,0%,67%,.5);
    --input-split: #ececec;
    --filter-icon: invert(0);
    --content-color: #3a3a3a;
    --color: #3d454c;
    --color-desc: #8b8787;
    --color-secondary: #5a5e66;
    --bg: #f8f8f8;
    --bg-secondary: #fff;
    --bg-third: #f1f1f1;
    --bg-fourth: #fff;
    --bg-fifth: #fff5f5;
    --bg-sixth: #d8d8d8;
    --bg-seventh: #f8f8f8;
    --bg-icon: #e4e4e4;
    --bg-hover-primary: #ff3a3a;
    --border-color: #dcdfe6;
    --border-color-primary: #ffcbcb;
    --border-color-secondary: #ffb7b7;
    --border-color-third: #ececec;
    --btn-border: #ffcbcb;
    --btn-primary-secondary: #ffd8d8;
    --btn-color: #ff3a3a;
    --btn-bg: #fff5f5;
    --folder: #ffe88c;
    --border: #ececec;
    --hr: #d8d8d8;
    --bg-input: #f9f9f9;
    --border-input: #dfdfdf;
    --hover-color: rgba(0,0,0,.04);
    --border-btn-basic: #ff3a3a;
    --color-slider: #ececec;
    --bg-tag: rgba(0,0,0,.04);
    --bg-card-hover: #fff;
    --bg-image: #ececec;
    --search-input-border: #3b3b3b;
    --boxshadow-search: #ececec;
    --bg-search-input: #fff;
    --bg-setting-card: #fff;
    --bg-slider: #f8f8f8;
    --bg-slider-active: #fff;
    --bg-switch: #f8f8f8;
    --bg-switch-core: #ececec;
    --border-tag: #acacac;
    --bg-article-translation: rgba(0,0,0,.02);
    --content-hover-bg: #ffcbcb;
    --bg-radio: #ff5252;
    --radio-color: #fff;
    --bg-chunk-yellow: #fae6b8;
    --bg-chunk-blue: #ececec;
    --bg-chunk-gray: #ececec;
    --bg-chunk-orange: #fae6b8;
    --border-chunk-color-gray: #ccc;
    --border-chunk-color-orange: #ffc84a;
    --content-color-analysis: #3a3a3a;
    --color-gray: #8b8787;
    --bg-radio-second: #1c1c1e;
    font-family: -apple-system,PingFangSC-Regular,AlibabaPuHuiTi,Microsoft Yahei,黑体,BlinkMacSystemFont,Segoe UI,Roboto,Oxygen,Ubuntu,Cantarell,Open Sans,Helvetica Neue,sans-serif;
    text-align: justify;
    word-break: break-all;
    color: var(--color);
    white-space: normal;
    font-size: 18px;
    box-sizing: border-box;
    margin: 0;
    line-height: 24px;
    vertical-align: middle;
    }
    .cloud-result{
    --color-grey: #dcdfe6;
    --color-grey-secondary: #8b8787;
    --color-grey-third: #acacac;
    --color-grey-fourth: #e4e4e4;
    --color-grey-fifth: #d8d8d8;
    --color-grey-sixth: #d1d1d1;
    --color-black-primary: #606266;
    --color-primary: #ff5252;
    --bg-primary: #ff3a3a;
    --border-bar: #e7e7e7;
    --color-blue-description: #46a3f4;
    --bg-switch-core-active: #ff5252;
    --bg-scrollbar: hsla(0,0%,67%,.5);
    --input-split: #ececec;
    --filter-icon: invert(0);
    --content-color: #3a3a3a;
    --color: #3d454c;
    --color-desc: #8b8787;
    --color-secondary: #5a5e66;
    --bg: #f8f8f8;
    --bg-secondary: #fff;
    --bg-third: #f1f1f1;
    --bg-fourth: #fff;
    --bg-fifth: #fff5f5;
    --bg-sixth: #d8d8d8;
    --bg-seventh: #f8f8f8;
    --bg-icon: #e4e4e4;
    --bg-hover-primary: #ff3a3a;
    --border-color: #dcdfe6;
    --border-color-primary: #ffcbcb;
    --border-color-secondary: #ffb7b7;
    --border-color-third: #ececec;
    --btn-border: #ffcbcb;
    --btn-primary-secondary: #ffd8d8;
    --btn-color: #ff3a3a;
    --btn-bg: #fff5f5;
    --folder: #ffe88c;
    --border: #ececec;
    --hr: #d8d8d8;
    --bg-input: #f9f9f9;
    --border-input: #dfdfdf;
    --hover-color: rgba(0,0,0,.04);
    --border-btn-basic: #ff3a3a;
    --color-slider: #ececec;
    --bg-tag: rgba(0,0,0,.04);
    --bg-card-hover: #fff;
    --bg-image: #ececec;
    --search-input-border: #3b3b3b;
    --boxshadow-search: #ececec;
    --bg-search-input: #fff;
    --bg-setting-card: #fff;
    --bg-slider: #f8f8f8;
    --bg-slider-active: #fff;
    --bg-switch: #f8f8f8;
    --bg-switch-core: #ececec;
    --border-tag: #acacac;
    --bg-article-translation: rgba(0,0,0,.02);
    --content-hover-bg: #ffcbcb;
    --bg-radio: #ff5252;
    --radio-color: #fff;
    --bg-chunk-yellow: #fae6b8;
    --bg-chunk-blue: #ececec;
    --bg-chunk-gray: #ececec;
    --bg-chunk-orange: #fae6b8;
    --border-chunk-color-gray: #ccc;
    --border-chunk-color-orange: #ffc84a;
    --content-color-analysis: #3a3a3a;
    --color-gray: #8b8787;
    --bg-radio-second: #1c1c1e;
    font-family: -apple-system,PingFangSC-Regular,AlibabaPuHuiTi,Microsoft Yahei,黑体,BlinkMacSystemFont,Segoe UI,Roboto,Oxygen,Ubuntu,Cantarell,Open Sans,Helvetica Neue,sans-serif;
    line-height: 1.4;
    text-align: justify;
    word-break: break-all;
    color: var(--color);
    font-size: 14px;
    white-space: normal;
    box-sizing: border-box;
    margin: 0;
    }

</style>
"""


MOJI_API_BASE = "https://api.mojidict.com/app/mojidict"
MOJI_PARSE_BASE = "https://api.mojidict.com/parse"
MOJI_APP_ID = "com.mojitec.mojidict"
MOJI_PARSE_APP_ID = "E62VyFVLMiW7kvbtVq3p"


def _moji_web_headers(session_token=""):
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "origin": "https://www.mojidict.com",
        "referer": "https://www.mojidict.com/",
        "X-MOJI-OS": "PCWeb",
        "x-MOJI-APP-ID": MOJI_APP_ID,
    }
    if session_token:
        headers["X-MOJI-TOKEN"] = session_token
        headers["X-MOJI-SESSION-ID"] = session_token
    return headers


def _create_moji_session():
    session = proxysession("cishu", "mojidict")
    session.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            )
        }
    )
    return session


def fetch_wechat_qrcode(session):
    resp = session.post(
        f"{MOJI_API_BASE}/api/v1/account/wechatServiceNoQrcode",
        headers=_moji_web_headers(),
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()
    qrcode_id = data.get("objectId", "")
    url = data.get("url", "")
    if not qrcode_id or not url:
        raise ValueError(data.get("message") or f"获取微信登录二维码失败: {data}")
    return qrcode_id, url


def fetch_app_qrcode(session):
    resp = session.get(
        f"{MOJI_API_BASE}/api/v1/account/qrcode",
        headers=_moji_web_headers(),
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()
    qrcode_id = data.get("objectId", "")
    if not qrcode_id:
        raise ValueError(data.get("message") or f"获取 App 登录二维码失败: {data}")
    return qrcode_id, f"https://m.mojidict.com/authLogin/scan?qrcodeId={qrcode_id}&app=dict"


def poll_qrcode_status(session, qrcode_id):
    resp = session.get(
        f"{MOJI_API_BASE}/api/v1/account/qrcode",
        params={"qrcodeId": qrcode_id},
        headers=_moji_web_headers(),
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def exchange_session_token(session, auth_data):
    if not isinstance(auth_data, dict):
        raise ValueError("扫码回调缺少授权信息")
    if auth_data.get("sessionToken"):
        return auth_data["sessionToken"]

    auth_name = auth_data.get("authName") or ""
    code = auth_data.get("code") or ""
    if auth_name == "WeChatAuth":
        payload = {"authName": "WeChatAuth", "authPayload": {"code": code, "platform": 3}}
    elif auth_name == "SessionAuth":
        payload = {"authName": "SessionAuth", "authPayload": {"code": code}}
    else:
        payload = {
            "authName": auth_name,
            "authPayload": auth_data.get("authPayload") or {"code": code},
        }

    resp = session.post(
        f"{MOJI_API_BASE}/api/v1/account/unifiedLogin",
        headers=_moji_web_headers(),
        json=payload,
        timeout=15,
    )
    data = resp.json()
    token = data.get("sessionToken") or ""
    if token:
        return token
    if data.get("needBindMobile"):
        raise ValueError("该账号尚未绑定手机号，请先前往 mojidict.com 绑定手机号后再试")
    raise ValueError(data.get("message") or f"登录换取凭证失败: {data}")


def fetch_user_profile(session, session_token):
    resp = session.get(
        f"{MOJI_PARSE_BASE}/users/me",
        headers={
            "origin": "https://www.mojidict.com",
            "referer": "https://www.mojidict.com/",
            "X-Parse-Application-Id": MOJI_PARSE_APP_ID,
            "X-Parse-Client-Version": "js3.4.1",
            "X-Parse-Session-Token": session_token,
        },
        timeout=15,
    )
    data = resp.json()
    if resp.status_code != 200:
        raise ValueError(data.get("error") or data.get("message") or f"HTTP {resp.status_code}")
    return (
        data.get("nickname")
        or data.get("username")
        or data.get("mobilePhoneNumber")
        or data.get("objectId")
        or "MOJi用户"
    )


def _render_qr_pixmap(text: str, box_size: int = 220) -> "QPixmap":
    mat = make_qr_matrix(text, ecl=Ecc.MEDIUM)
    n = len(mat)
    quiet = 4
    total = n + quiet * 2
    scale = max(4, box_size // total)
    canvas = total * scale
    pixmap = QPixmap(canvas, canvas)
    pixmap.fill(QColor("#ffffff"))
    painter = QPainter(pixmap)
    dark = QColor("#111827")
    for y, row in enumerate(mat):
        for x, cell in enumerate(row):
            if cell:
                painter.fillRect((x + quiet) * scale, (y + quiet) * scale, scale, scale, dark)
    painter.end()
    return pixmap


class MojiQrLoginDialog(LDialog):
    qrReady = pyqtSignal(int, str, str)
    qrFailed = pyqtSignal(int, str)
    pollResult = pyqtSignal(int, dict)
    loginSuccess = pyqtSignal(int, str, str)
    loginFailed = pyqtSignal(int, str)

    def __init__(self, parent=None, on_success=None):
        super().__init__(parent)
        self._on_success = on_success
        self._mode = "wechat"  # "wechat" | "app"
        self._qrcode_id = ""
        self._gen = 0
        self._closed = False
        self._polling_busy = False
        self._session = _create_moji_session()

        self.setWindowTitle("MOJi 辞书扫码登录")
        self.setFixedWidth(360)
        self.setStyleSheet(
            "QDialog { background-color: #f8fafc; color: #1e293b; }"
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(12)

        # 顶部登录方式切换
        tab_row = QHBoxLayout()
        tab_row.setSpacing(8)
        self._btn_wechat = LPushButton("微信扫码登录")
        self._btn_app = LPushButton("MOJi App 扫码")
        for btn in (self._btn_wechat, self._btn_app):
            btn.setCheckable(True)
            btn.setFixedHeight(32)
            tab_row.addWidget(btn)
        self._btn_wechat.clicked.connect(lambda: self._switch_mode("wechat"))
        self._btn_app.clicked.connect(lambda: self._switch_mode("app"))
        root.addLayout(tab_row)

        # 二维码白色卡片容器（固定纯白背景以保证识别率）
        qr_card = QFrame()
        qr_card.setFixedSize(252, 252)
        qr_card.setStyleSheet(
            "QFrame { background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px; }"
        )
        qr_lay = QVBoxLayout(qr_card)
        qr_lay.setContentsMargins(12, 12, 12, 12)
        self._qr_label = QLabel()
        self._qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._qr_label.setStyleSheet("border: none; color: #64748b; font-size: 13px;")
        qr_lay.addWidget(self._qr_label)
        root.addWidget(qr_card, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._hint_label = LLabel("")
        self._hint_label.setWordWrap(True)
        self._hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._hint_label.setStyleSheet("color: #475569; font-size: 12px;")
        root.addWidget(self._hint_label)

        self._status_label = LLabel("")
        self._status_label.setWordWrap(True)
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status_label.setStyleSheet("color: #2563eb; font-size: 13px; font-weight: bold;")
        root.addWidget(self._status_label)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        self._btn_refresh = LPushButton("刷新二维码")
        self._btn_close = LPushButton("取消")
        self._btn_refresh.setFixedHeight(32)
        self._btn_close.setFixedHeight(32)
        self._btn_refresh.clicked.connect(self._load_qrcode)
        self._btn_close.clicked.connect(self.close)
        btn_row.addWidget(self._btn_refresh)
        btn_row.addWidget(self._btn_close)
        root.addLayout(btn_row)

        self._poll_timer = QTimer(self)
        self._poll_timer.setInterval(2500)
        self._poll_timer.timeout.connect(self._poll_once)

        self._expire_timer = QTimer(self)
        self._expire_timer.setSingleShot(True)
        self._expire_timer.setInterval(290000)
        self._expire_timer.timeout.connect(self._on_expired)

        self.qrReady.connect(self._handle_qr_ready)
        self.qrFailed.connect(self._handle_qr_failed)
        self.pollResult.connect(self._handle_poll_result)
        self.loginSuccess.connect(self._handle_login_success)
        self.loginFailed.connect(self._handle_login_failed)

        self._switch_mode("wechat")

    def _update_tab_styles(self):
        active = (
            "QPushButton { background-color: #ef4444; color: #ffffff; border: 1px solid #ef4444; "
            "border-radius: 6px; font-weight: bold; font-size: 12px; }"
        )
        inactive = (
            "QPushButton { background-color: #ffffff; color: #475569; border: 1px solid #cbd5e1; "
            "border-radius: 6px; font-size: 12px; }"
            "QPushButton:hover { background-color: #f1f5f9; }"
        )
        self._btn_wechat.setChecked(self._mode == "wechat")
        self._btn_app.setChecked(self._mode == "app")
        self._btn_wechat.setStyleSheet(active if self._mode == "wechat" else inactive)
        self._btn_app.setStyleSheet(active if self._mode == "app" else inactive)

    def _switch_mode(self, mode):
        self._mode = mode
        self._update_tab_styles()
        if mode == "wechat":
            self._hint_label.setText("请使用微信「扫一扫」扫描二维码并确认登录")
        else:
            self._hint_label.setText("请打开手机「MOJi辞書」App → 我的 → 右上角扫一扫")
        self._load_qrcode()

    def _load_qrcode(self):
        self._poll_timer.stop()
        self._expire_timer.stop()
        self._gen += 1
        gen = self._gen
        mode = self._mode
        self._qrcode_id = ""
        self._polling_busy = False
        self._qr_label.setPixmap(QPixmap())
        self._qr_label.setText("正在获取二维码...")
        self._set_status("正在请求登录二维码...", "#2563eb")

        def worker():
            try:
                if mode == "wechat":
                    qid, url = fetch_wechat_qrcode(self._session)
                else:
                    qid, url = fetch_app_qrcode(self._session)
                self.qrReady.emit(gen, qid, url)
            except Exception as exc:
                self.qrFailed.emit(gen, str(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _set_status(self, text, color="#475569"):
        self._status_label.setStyleSheet(f"color: {color}; font-size: 13px; font-weight: bold;")
        self._status_label.setText(text)

    def _handle_qr_ready(self, gen, qid, url):
        if self._closed or gen != self._gen:
            return
        self._qrcode_id = qid
        pixmap = _render_qr_pixmap(url, 224)
        self._qr_label.setText("")
        self._qr_label.setPixmap(
            pixmap.scaled(
                224,
                224,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.FastTransformation,
            )
        )
        self._set_status("等待扫码...", "#475569")
        self._poll_timer.start()
        self._expire_timer.start()

    def _handle_qr_failed(self, gen, err):
        if self._closed or gen != self._gen:
            return
        self._qr_label.setText("二维码加载失败")
        self._set_status(f"获取失败：{err}", "#dc2626")

    def _on_expired(self):
        if self._closed:
            return
        self._poll_timer.stop()
        self._gen += 1
        self._set_status("二维码已过期，请点击「刷新二维码」", "#dc2626")

    def _poll_once(self):
        if self._closed or not self._qrcode_id or self._polling_busy:
            return
        self._polling_busy = True
        gen = self._gen
        qid = self._qrcode_id

        def worker():
            try:
                data = poll_qrcode_status(self._session, qid)
                self.pollResult.emit(gen, data)
            except Exception:
                self.pollResult.emit(gen, {})

        threading.Thread(target=worker, daemon=True).start()

    def _handle_poll_result(self, gen, data):
        self._polling_busy = False
        if self._closed or gen != self._gen or not data:
            return
        status = data.get("status", "")
        if status == "scanned":
            self._set_status("已扫描，请在手机上确认登录...", "#d97706")
        elif status == "accept":
            self._poll_timer.stop()
            self._expire_timer.stop()
            self._set_status("已确认，正在获取登录凭证...", "#2563eb")
            auth_data = data.get("authData") or {}

            def worker():
                try:
                    token = exchange_session_token(self._session, auth_data)
                    try:
                        username = fetch_user_profile(self._session, token)
                    except Exception:
                        username = "MOJi用户"
                    self.loginSuccess.emit(gen, token, username)
                except Exception as exc:
                    self.loginFailed.emit(gen, str(exc))

            threading.Thread(target=worker, daemon=True).start()

    def _handle_login_success(self, gen, token, username):
        if self._closed or gen != self._gen:
            return
        self._set_status(f"登录成功：{username}", "#16a34a")
        if self._on_success:
            self._on_success(token, username)
        self.accept()

    def _handle_login_failed(self, gen, err):
        if self._closed or gen != self._gen:
            return
        self._set_status(f"登录失败：{err}", "#dc2626")

    def closeEvent(self, event):
        self._closed = True
        self._gen += 1
        self._poll_timer.stop()
        self._expire_timer.stop()
        super().closeEvent(event)


class moji_account_widget(QWidget):
    verifyDone = pyqtSignal(bool, str)

    def __init__(self, dd: dict, key: str = "session_token"):
        super().__init__()
        self._key = key
        self._username = dd.get("username", "") or ""
        token = dd.get(key, "") or ""

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(6)

        # 第一行：登录状态 + 操作按钮
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(8)
        self._status = LLabel("")
        self._btn_scan = LPushButton("扫码登录")
        self._btn_verify = LPushButton("验证凭证")
        self._btn_logout = LPushButton("退出登录")
        self._btn_scan.clicked.connect(self._open_scan_dialog)
        self._btn_verify.clicked.connect(self._verify_token)
        self._btn_logout.clicked.connect(self._logout)
        top.addWidget(self._status, 1)
        top.addWidget(self._btn_scan)
        top.addWidget(self._btn_verify)
        top.addWidget(self._btn_logout)
        root.addLayout(top)

        # 第二行：SessionToken 文本框（扫码自动填入，也可手动粘贴或排查）
        bot = QHBoxLayout()
        bot.setContentsMargins(0, 0, 0, 0)
        bot.setSpacing(6)
        self._token_edit = QLineEdit(token)
        self._token_edit.setPlaceholderText("扫码后自动填入 SessionToken，也可手动粘贴")
        self._token_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self._token_edit.textChanged.connect(self._on_token_edited)
        self._btn_eye = LPushButton("显示")
        self._btn_eye.setCheckable(True)
        self._btn_eye.toggled.connect(self._toggle_eye)
        bot.addWidget(self._token_edit, 1)
        bot.addWidget(self._btn_eye)
        root.addLayout(bot)

        self.verifyDone.connect(self._on_verify_done)
        self._refresh_status()

    def _toggle_eye(self, checked):
        self._token_edit.setEchoMode(
            QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
        )
        self._btn_eye.setText("隐藏" if checked else "显示")

    def _on_token_edited(self, _text):
        self._refresh_status()

    def _refresh_status(self, extra_msg=""):
        token = self._token_edit.text().strip()
        if extra_msg:
            self._status.setText(extra_msg)
        elif token:
            who = self._username or "已配置凭证"
            self._status.setText(f"已登录：{who}")
            self._status.setStyleSheet("color: #16a34a; font-weight: bold;")
        else:
            self._status.setText("未登录（仅可查精确词条）")
            self._status.setStyleSheet("color: #64748b;")
        self._btn_verify.setEnabled(bool(token))
        self._btn_logout.setEnabled(bool(token))

    def _open_scan_dialog(self):
        def _on_ok(token, username):
            self._username = username
            self._token_edit.setText(token)
            self._status.setStyleSheet("color: #16a34a; font-weight: bold;")
            self._refresh_status(f"已登录：{username}（点击下方「确定」生效）")

        dlg = MojiQrLoginDialog(self.window(), on_success=_on_ok)
        dlg.exec()

    def _verify_token(self):
        token = self._token_edit.text().strip()
        if not token:
            return
        self._btn_verify.setEnabled(False)
        self._status.setStyleSheet("color: #2563eb;")
        self._status.setText("正在验证登录状态...")

        def worker():
            try:
                session = _create_moji_session()
                name = fetch_user_profile(session, token)
                self.verifyDone.emit(True, name)
            except Exception as exc:
                self.verifyDone.emit(False, str(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _on_verify_done(self, ok, info):
        self._btn_verify.setEnabled(bool(self._token_edit.text().strip()))
        if ok:
            self._username = info
            self._status.setStyleSheet("color: #16a34a; font-weight: bold;")
            self._refresh_status(f"凭证有效：{info}")
        else:
            self._status.setStyleSheet("color: #dc2626;")
            self._refresh_status(f"凭证无效或已过期：{info}")

    def _logout(self):
        self._username = ""
        self._token_edit.clear()
        self._refresh_status()

    def updateValues(self):
        token = self._token_edit.text().strip()
        return {
            self._key: token,
            "username": self._username if token else "",
        }


class Cishu(cishubase):
    def mojiclicksearch(self, word):

        headers = {
            "accept": "*/*",
            "accept-language": "zh-CN,zh;q=0.9,ar;q=0.8,sq;q=0.7,ru;q=0.6",
            "origin": "https://www.mojidict.com",
            "priority": "u=1, i",
            "referer": "https://www.mojidict.com/",
            "sec-ch-ua": '"Chromium";v="124", "Google Chrome";v="124", "Not-A.Brand";v="99"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-site",
        }
        data = {
            "searchText": word,
            "langEnv": "zh-CN_ja",
            "_ClientVersion": "js3.4.1",
            "_ApplicationId": MOJI_PARSE_APP_ID,
            "g_os": "PCWeb",
            "g_ver": "v4.8.8.20240829",
            "_InstallationId": "563b6bd3-e514-46fb-8557-d6138311a06c",
        }

        response = self.proxysession.post(
            f"{MOJI_PARSE_BASE}/functions/word-clickSearchV2",
            headers=headers,
            json=data,
        )

        result = response.json()["result"]["result"]
        word = result["word"]

        subdetails = result["subdetails"]
        collect = []
        relaid = []

        for subdetail in subdetails:
            title = subdetail["title"]

            good = False
            for i in range(len(relaid)):
                if relaid[i] == subdetail["relaId"]:
                    if subdetail["lang"] == "zh-CN":
                        collect[i] = title + collect[i]
                    elif subdetail["lang"] == "ja":
                        title = "(" + title + ")"
                        collect[i] = collect[i] + title
                    good = True
            if not good:
                collect.append(title)
                relaid.append(subdetail["relaId"])
        excerpt = word[0]["excerpt"]
        accent = word[0]["accent"]
        spell = word[0]["spell"]
        pron = word[0]["pron"]

        spell = "<span>{}｜{}{}</span>".format(spell, pron, accent)
        spell = '<div class="spell" style="font-size: 18px;">{}</div>'.format(spell)
        m_type = re.match(r"\[(.*?)\]", excerpt)
        _type = '<p class="type">{}</p>'.format(m_type.group(1) if m_type else "")
        klass = "luna" + str(uuid.uuid4())
        for i in range(len(collect)):
            collect[i] = "<p>{}. {}</p>".format(i + 1, collect[i])
        detail = """<div class="detail">{}{}</div>""".format(_type, "".join(collect))
        result = '<div class="{}">{}{}</div>'.format(klass, spell, detail)
        result += style.replace("cloud-result", klass)
        return result

    @staticmethod
    def _format_zonghe_items(items):
        parts = []
        for i in items:
            title = re.sub(r"</?em>", "", i.get("title") or "")
            excerpt = re.sub(r"</?em>", "", i.get("excerpt") or "")
            if title or excerpt:
                parts.append("{}<br>{}<br><br>".format(title, excerpt))
        return "".join(parts)

    def _mojizonghe_web(self, word, session_token):
        response = self.proxysession.get(
            f"{MOJI_API_BASE}/api/v1/web/search/all",
            params={"text": word, "types": ["102", "106", "103"], "highlight": "false"},
            headers=_moji_web_headers(session_token),
            timeout=15,
        )
        data = response.json()
        code = data.get("code")
        if response.status_code in (400, 401, 403) and code in (100000006, 209):
            return None, True
        if code == 100000006:
            return None, True
        items = (data.get("word") or {}).get("list") or []
        return self._format_zonghe_items(items), False

    def _mojizonghe_union(self, word, session_token=""):
        payload = {
            "functions": [
                {
                    "name": "search-all",
                    "params": {
                        "text": word,
                        "types": [102, 106, 103],
                    },
                },
            ],
            "_ClientVersion": "js3.4.1",
            "_ApplicationId": MOJI_PARSE_APP_ID,
            "g_os": "PCWeb",
            "g_ver": "v4.8.8.20240829",
            "_InstallationId": "563b6bd3-e514-46fb-8557-d6138311a06c",
        }
        if session_token:
            payload["_SessionToken"] = session_token

        response = self.proxysession.post(
            f"{MOJI_PARSE_BASE}/functions/union-api",
            json=payload,
            headers={
                "accept": "*/*",
                "accept-language": "zh-CN,zh;q=0.9,ar;q=0.8,sq;q=0.7,ru;q=0.6",
                "content-type": "text/plain",
                "origin": "https://www.mojidict.com",
                "priority": "u=1, i",
                "referer": "https://www.mojidict.com/",
                "sec-ch-ua": '"Not)A;Brand";v="99", "Google Chrome";v="127", "Chromium";v="127"',
                "sec-ch-ua-mobile": "?0",
                "sec-ch-ua-platform": '"Windows"',
                "sec-fetch-dest": "empty",
                "sec-fetch-mode": "cors",
                "sec-fetch-site": "same-site",
            },
            timeout=15,
        )
        data = response.json()
        search_all = (data.get("result") or {}).get("results", {}).get("search-all", {})
        if search_all.get("code") == 100000006 or data.get("code") in (209, 100000006):
            return None, True
        items = (
            ((search_all.get("result") or {}).get("word") or {}).get("searchResult")
            or []
        )
        return self._format_zonghe_items(items), False

    def mojizonghe(self, word):
        session_token = (self.config.get("session_token") or "").strip()
        if session_token:
            html, unauth = self._mojizonghe_web(word, session_token)
            if html:
                return html
            # 若新版网页接口无结果或异常，回退尝试旧接口携带 _SessionToken
            html2, unauth2 = self._mojizonghe_union(word, session_token)
            if html2:
                return html2
            if unauth or unauth2:
                return '<p style="color:#dc2626;font-size:13px;">MOJi 登录已失效或无权限，请在「设置 → 辞书 → Moji辞书」中重新扫码登录。</p>'
            return ""

        html, unauth = self._mojizonghe_union(word, "")
        if html:
            return html
        if unauth:
            return '<p style="color:#8b8787;font-size:13px;">未登录 MOJi 账号，综合/相似词列表需登录后查看（请在「设置 → 辞书 → Moji辞书」中扫码登录）。</p>'
        return ""

    def search(self, word):

        result = ""
        try:
            result += self.mojiclicksearch(word)
            result += "<hr>"
        except:
            print_exc()
        try:
            result += self.mojizonghe(word)
        except:
            print_exc()
        if result:
            return '<div style="padding:10px">{}</div>'.format(result)

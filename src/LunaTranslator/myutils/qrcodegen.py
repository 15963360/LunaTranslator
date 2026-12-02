"""纯 Python 零依赖 QR Code 生成器（ISO/IEC 18004，支持 Byte 模式与 L/M/Q/H 纠错级别）。"""

from enum import Enum


class Ecc(Enum):
    LOW = (0, 1)
    MEDIUM = (1, 0)
    QUARTILE = (2, 3)
    HIGH = (3, 2)

    def __init__(self, ordinal: int, formatbits: int) -> None:
        self.ordinal = ordinal
        self.formatbits = formatbits


_ECC_CODEWORDS_PER_BLOCK = (
    # Version: (note index 0 is unused)
    (-1, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28, 28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30),  # Low
    (-1, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28),  # Medium
    (-1, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24, 28, 26, 24, 20, 30, 24, 28, 28, 26, 30, 28, 30, 30, 30, 30, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30),  # Quartile
    (-1, 17, 28, 22, 16, 22, 28, 26, 26, 24, 28, 24, 28, 22, 24, 24, 30, 28, 28, 26, 28, 30, 24, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30),  # High
)

_NUM_ERROR_CORRECTION_BLOCKS = (
    (-1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 4, 4, 6, 6, 6, 6, 7, 8, 8, 9, 9, 10, 12, 12, 12, 13, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 24, 25),  # Low
    (-1, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10, 10, 11, 13, 14, 16, 17, 17, 18, 20, 21, 23, 25, 26, 28, 29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49),  # Medium
    (-1, 1, 1, 2, 2, 4, 4, 6, 6, 8, 8, 8, 10, 12, 16, 12, 17, 16, 18, 21, 20, 23, 23, 25, 27, 29, 34, 34, 35, 38, 40, 43, 45, 48, 51, 53, 56, 59, 62, 65, 68),  # Quartile
    (-1, 1, 1, 2, 4, 4, 4, 5, 6, 8, 8, 11, 11, 16, 16, 18, 16, 19, 21, 25, 25, 25, 34, 30, 32, 35, 37, 40, 42, 45, 48, 51, 54, 57, 60, 63, 66, 70, 74, 77, 81),  # High
)

_PENALTY_N1 = 3
_PENALTY_N2 = 3
_PENALTY_N3 = 40
_PENALTY_N4 = 10


def _get_num_raw_data_modules(ver: int) -> int:
    result = (16 * ver + 128) * ver + 64
    if ver >= 2:
        numalign = ver // 7 + 2
        result -= (25 * numalign - 10) * numalign - 55
        if ver >= 7:
            result -= 36
    return result


def _get_num_data_codewords(ver: int, ecl: Ecc) -> int:
    return (
        _get_num_raw_data_modules(ver) // 8
        - _ECC_CODEWORDS_PER_BLOCK[ecl.ordinal][ver]
        * _NUM_ERROR_CORRECTION_BLOCKS[ecl.ordinal][ver]
    )


def _reed_solomon_compute_divisor(degree: int) -> list:
    result = [0] * (degree - 1) + [1]
    root = 1
    for _ in range(degree):
        for j in range(degree):
            result[j] = _reed_solomon_multiply(result[j], root)
            if j + 1 < degree:
                result[j] ^= result[j + 1]
        root = _reed_solomon_multiply(root, 0x02)
    return result


def _reed_solomon_compute_remainder(data: list, divisor: list) -> list:
    result = [0] * len(divisor)
    for b in data:
        factor = b ^ result.pop(0)
        result.append(0)
        for i, d in enumerate(divisor):
            result[i] ^= _reed_solomon_multiply(d, factor)
    return result


def _reed_solomon_multiply(x: int, y: int) -> int:
    z = 0
    for i in reversed(range(8)):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def _append_bits(val: int, numbits: int, bb: list) -> None:
    for i in reversed(range(numbits)):
        bb.append((val >> i) & 1)


def _get_alignment_pattern_positions(ver: int) -> list:
    if ver == 1:
        return []
    numalign = ver // 7 + 2
    step = 26 if ver == 32 else (ver * 4 + numalign * 2 + 1) // (numalign * 2 - 2) * 2
    result = [ver * 4 + 10]
    while len(result) < numalign - 1:
        result.insert(0, result[0] - step)
    result.insert(0, 6)
    return result


def _encode_byte_qr(data: bytes, ecl: Ecc = Ecc.MEDIUM) -> "list[list[bool]]":
    # 查找最小可用版本号（Byte 模式：4 位模式指示 + 字符计数位 + 8*len 数据位）
    version = None
    for ver in range(1, 41):
        cc_bits = 8 if ver <= 9 else 16
        data_bits_needed = 4 + cc_bits + len(data) * 8
        capacity_bits = _get_num_data_codewords(ver, ecl) * 8
        if data_bits_needed <= capacity_bits:
            version = ver
            break
    if version is None:
        raise ValueError("Data too long for QR Code")

    cc_bits = 8 if version <= 9 else 16
    bb = []
    _append_bits(0b0100, 4, bb)  # Byte mode
    _append_bits(len(data), cc_bits, bb)
    for b in data:
        _append_bits(b, 8, bb)

    data_cap_bits = _get_num_data_codewords(version, ecl) * 8
    _append_bits(0, min(4, data_cap_bits - len(bb)), bb)
    while len(bb) % 8 != 0:
        bb.append(0)
    pad_byte = 0xEC
    while len(bb) < data_cap_bits:
        _append_bits(pad_byte, 8, bb)
        pad_byte ^= 0xEC ^ 0x11

    datacodewords = []
    for i in range(0, len(bb), 8):
        val = 0
        for bit in bb[i : i + 8]:
            val = (val << 1) | bit
        datacodewords.append(val)

    # RS 分块与交织
    numblocks = _NUM_ERROR_CORRECTION_BLOCKS[ecl.ordinal][version]
    blockecclen = _ECC_CODEWORDS_PER_BLOCK[ecl.ordinal][version]
    rawcodewords = _get_num_raw_data_modules(version) // 8
    numshortblocks = numblocks - rawcodewords % numblocks
    shortblocklen = rawcodewords // numblocks
    blocks = []
    rsdiv = _reed_solomon_compute_divisor(blockecclen)
    k = 0
    for i in range(numblocks):
        dat = datacodewords[k : k + shortblocklen - blockecclen + (0 if i < numshortblocks else 1)]
        k += len(dat)
        ecc = _reed_solomon_compute_remainder(dat, rsdiv)
        if i < numshortblocks:
            dat.append(0)
        blocks.append(dat + ecc)

    allcodewords = []
    for i in range(len(blocks[0])):
        for j, blk in enumerate(blocks):
            if i != shortblocklen - blockecclen or j >= numshortblocks:
                allcodewords.append(blk[i])

    # 构建矩阵并绘制功能图样
    size = version * 4 + 17
    modules = [[False] * size for _ in range(size)]
    isfunction = [[False] * size for _ in range(size)]

    def set_func(x: int, y: int, isdark: bool) -> None:
        modules[y][x] = isdark
        isfunction[y][x] = True

    # Timing patterns
    for i in range(size):
        set_func(6, i, i % 2 == 0)
        set_func(i, 6, i % 2 == 0)

    # Finder patterns
    def draw_finder(x: int, y: int) -> None:
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                xx, yy = x + dx, y + dy
                if 0 <= xx < size and 0 <= yy < size:
                    dist = max(abs(dx), abs(dy))
                    set_func(xx, yy, dist != 2 and dist != 4)

    draw_finder(3, 3)
    draw_finder(size - 4, 3)
    draw_finder(3, size - 4)

    # Alignment patterns
    alignpos = _get_alignment_pattern_positions(version)
    numalign = len(alignpos)
    for i in range(numalign):
        for j in range(numalign):
            if not (
                (i == 0 and j == 0)
                or (i == 0 and j == numalign - 1)
                or (i == numalign - 1 and j == 0)
            ):
                cx, cy = alignpos[i], alignpos[j]
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        set_func(cx + dx, cy + dy, max(abs(dx), abs(dy)) != 1)

    # Format bits placeholder
    def draw_format(mask: int) -> None:
        fdata = (ecl.formatbits << 3) | mask
        rem = fdata
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        bits = ((fdata << 10) | rem) ^ 0x5412
        for i in range(0, 6):
            set_func(8, i, ((bits >> i) & 1) != 0)
        set_func(8, 7, ((bits >> 6) & 1) != 0)
        set_func(8, 8, ((bits >> 7) & 1) != 0)
        set_func(7, 8, ((bits >> 8) & 1) != 0)
        for i in range(9, 15):
            set_func(14 - i, 8, ((bits >> i) & 1) != 0)
        for i in range(0, 8):
            set_func(size - 1 - i, 8, ((bits >> i) & 1) != 0)
        for i in range(8, 15):
            set_func(8, size - 15 + i, ((bits >> i) & 1) != 0)
        set_func(8, size - 8, True)

    draw_format(0)

    # Version bits
    if version >= 7:
        rem = version
        for _ in range(12):
            rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
        bits = (version << 12) | rem
        for i in range(18):
            bit = ((bits >> i) & 1) != 0
            a = size - 11 + i % 3
            b = i // 3
            set_func(a, b, bit)
            set_func(b, a, bit)

    # 填充数据码字
    i = 0
    right = size - 1
    while right >= 1:
        if right == 6:
            right -= 1
        for vert in range(size):
            for j in range(2):
                x = right - j
                upward = ((right + 1) & 2) == 0
                y = (size - 1 - vert) if upward else vert
                if not isfunction[y][x] and i < len(allcodewords) * 8:
                    modules[y][x] = ((allcodewords[i >> 3] >> (7 - (i & 7))) & 1) != 0
                    i += 1
        right -= 2

    def apply_mask(mask: int) -> None:
        for y in range(size):
            for x in range(size):
                if isfunction[y][x]:
                    continue
                if mask == 0:
                    inv = (x + y) % 2 == 0
                elif mask == 1:
                    inv = y % 2 == 0
                elif mask == 2:
                    inv = x % 3 == 0
                elif mask == 3:
                    inv = (x + y) % 3 == 0
                elif mask == 4:
                    inv = (x // 3 + y // 2) % 2 == 0
                elif mask == 5:
                    inv = x * y % 2 + x * y % 3 == 0
                elif mask == 6:
                    inv = (x * y % 2 + x * y % 3) % 2 == 0
                else:
                    inv = ((x + y) % 2 + x * y % 3) % 2 == 0
                if inv:
                    modules[y][x] = not modules[y][x]

    def finder_penalty_count_patterns(runhistory: list) -> int:
        n = runhistory[1]
        core = (
            n > 0
            and runhistory[2] == n
            and runhistory[3] == n * 3
            and runhistory[4] == n
            and runhistory[5] == n
        )
        return (
            (1 if core and runhistory[0] >= n * 4 and runhistory[6] >= n else 0)
            + (1 if core and runhistory[6] >= n * 4 and runhistory[0] >= n else 0)
        ) * _PENALTY_N3

    def finder_penalty_terminate_and_count(currentcolor: bool, currentrunlength: int, runhistory: list) -> int:
        if currentcolor:
            runhistory.pop()
            runhistory.insert(0, currentrunlength)
            currentrunlength = 0
        currentrunlength += size
        runhistory.pop()
        runhistory.insert(0, currentrunlength)
        return finder_penalty_count_patterns(runhistory)

    def get_penalty_score() -> int:
        result = 0
        # 水平扫描
        for y in range(size):
            runcolor = False
            runx = 0
            runhistory = [0] * 7
            for x in range(size):
                if modules[y][x] == runcolor:
                    runx += 1
                    if runx == 5:
                        result += _PENALTY_N1
                    elif runx > 5:
                        result += 1
                else:
                    runhistory.pop()
                    runhistory.insert(0, runx)
                    if not runcolor:
                        result += finder_penalty_count_patterns(runhistory)
                    runcolor = modules[y][x]
                    runx = 1
            result += finder_penalty_terminate_and_count(runcolor, runx, runhistory)
        # 垂直扫描
        for x in range(size):
            runcolor = False
            runy = 0
            runhistory = [0] * 7
            for y in range(size):
                if modules[y][x] == runcolor:
                    runy += 1
                    if runy == 5:
                        result += _PENALTY_N1
                    elif runy > 5:
                        result += 1
                else:
                    runhistory.pop()
                    runhistory.insert(0, runy)
                    if not runcolor:
                        result += finder_penalty_count_patterns(runhistory)
                    runcolor = modules[y][x]
                    runy = 1
            result += finder_penalty_terminate_and_count(runcolor, runy, runhistory)
        # 2x2 同色块
        for y in range(size - 1):
            for x in range(size - 1):
                color = modules[y][x]
                if (
                    color == modules[y][x + 1]
                    and color == modules[y + 1][x]
                    and color == modules[y + 1][x + 1]
                ):
                    result += _PENALTY_N2
        # 黑白比例
        dark = sum(sum(1 for cell in row if cell) for row in modules)
        total = size * size
        k = (abs(dark * 20 - total * 10) + total - 1) // total - 1
        result += k * _PENALTY_N4
        return result

    best_mask = 0
    min_penalty = 1 << 60
    for mask in range(8):
        apply_mask(mask)
        draw_format(mask)
        penalty = get_penalty_score()
        if penalty < min_penalty:
            best_mask = mask
            min_penalty = penalty
        apply_mask(mask)
    apply_mask(best_mask)
    draw_format(best_mask)
    return modules


def make_qr_matrix(text: str, ecl: Ecc = Ecc.MEDIUM) -> "list[list[bool]]":
    return _encode_byte_qr(text.encode("utf-8"), ecl=ecl)

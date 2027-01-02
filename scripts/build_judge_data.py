# -*- coding: utf-8 -*-
"""生成课程设计 18 题的判题测试数据 src/codesign-judge/judge.js

流程：
  1. 合成 stocks.txt / detail/ / entity.txt / relation.txt（与 AC 代码解析格式一致）
  2. 每题设计 2~3 个用例的 input.txt 内容
  3. 用 WSL g++ 编译用户的 AC 提交，实跑得到期望 result.txt
  4. 输出 {pid: {files, cases:[{input, expect}]}} -> judge.js
"""
import os, re, subprocess, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CPP_DIR = os.path.join(os.path.dirname(ROOT), "舞动算法导出",
                       "数据结构26秋-课程设计_提交包", "数据结构26秋", "240205606_瞿铭")
OUT = os.path.join(ROOT, "src", "codesign-judge")
WSL_ROOT = lambda p: subprocess.run(
    ["wsl", "bash", "-c", "wslpath " + json.dumps(p.replace("\\", "/"), ensure_ascii=False)],
    capture_output=True, text=True).stdout.strip()

# ---------- stocks.txt：平台真实格式（中文标签:值，段间单独 # 行） ----------
# 标签字节长度与 2063 版 substr 偏移对照：CODE:5 股票简称:13 英文名:10 机构名称:13
# 上市交易所:16 行业编码:13 行业大类:13 行业二级类:16 上市日期:13 省份:7 城市:7
# 法人:7 地址:7 网址:10* 邮箱:7 电话:7 主营业务:13 经营范围:13（*substr版会带前缀，AC期望不受影响）
TAGS = ["CODE", "股票简称", "英文名", "机构名称", "上市交易所", "行业编码",
        "行业大类", "行业二级类", "上市日期", "省份", "城市", "法人",
        "地址", "网址", "邮箱", "电话", "主营业务", "经营范围"]

STOCKS = [
    ["300301", "云汉芯城", "YHHX", "上海云汉芯城股份有限公司", "深圳证券交易所",
     "BK0449", "信息科技", "电子元器件分销", "20241231", "上海市", "上海市",
     "曾剑锋", "上海市松江区", "www.yhxc.com", "ir@yhxc.com", "021-57000000",
     "电子元器件销售", "元器件分销及供应链服务"],
    ["600519", "贵州茅台", "GZMT", "贵州茅台酒股份有限公司", "上海证券交易所",
     "BK0450", "消费", "白酒制造", "20241230", "贵州省", "遵义市",
     "张德芹", "仁怀市茅台镇", "www.moutai.com", "ir@moutai.com", "0852-2386000",
     "酒类销售", "茅台酒及系列酒生产销售"],
    ["000001", "平安银行", "PAYH", "平安银行股份有限公司", "深圳证券交易所",
     "BK0475", "金融", "货币金融服务", "20241229", "广东省", "深圳市",
     "谢永林", "深圳市福田区", "bank.pingan.com", "ir@payh.com", "0755-00000001",
     "银行业务", "存贷款及中间业务"],
    ["688111", "中芯北京", "ZGBJ", "中芯国际集成电路制造有限公司", "上海证券交易所",
     "BK0449", "信息科技", "半导体制造", "20241228", "上海市", "上海市",
     "刘训峰", "北京市经开区", "www.smic.com", "ir@smic.com", "010-00000002",
     "芯片制造", "晶圆代工及技术服务"],
    ["300002", "云汉兄弟", "YHXD", "云汉兄弟电子股份有限公司", "深圳证券交易所",
     "BK0449", "信息科技", "电子元器件分销", "20241227", "上海市", "上海市",
     "测试法人", "上海市嘉定区", "www.yhxd.com", "ir@yhxd.com", "021-57000002",
     "电子元器件销售", "元器件分销服务"],
]

def make_stocks():
    segs = []
    for st in STOCKS:
        lines = [f"{TAGS[i]}:{st[i]}" for i in range(18)]
        segs.append("\n".join(lines))
    return "\n#\n".join(segs) + "\n"

def make_detail(code):
    rows = {
        "300301": ["20241227 20.500 21.300 21.800 20.100 8120000 172000000 3.910 0.410 0.800",
                   "20241228 21.300 20.900 21.500 20.600 6900000 145000000 -1.880 -0.400 -0.400",
                   "20241229 20.900 21.750 22.000 20.800 7500000 161000000 4.070 0.850 0.850"],
        "600519": ["20241227 1450.000 1468.000 1475.000 1444.000 2100000 3050000000 0.620 9.000 9.000",
                   "20241228 1468.000 1455.000 1470.000 1450.000 1900000 2770000000 -0.880 -13.000 -13.000",
                   "20241229 1455.000 1472.000 1480.000 1452.000 2300000 3380000000 1.170 17.000 17.000"],
    }.get(code, [
        "20241227 10.000 10.200 10.400 9.900 5200000 53000000 1.200 0.120 0.120",
        "20241228 10.200 10.100 10.300 10.000 4800000 49000000 -0.980 -0.100 -0.100",
        "20241229 10.100 10.450 10.500 10.050 6100000 63000000 3.470 0.350 0.350",
        "20241230 10.450 10.300 10.600 10.200 5500000 57000000 -1.440 -0.150 -0.150"])
    return "\n".join(rows) + "\n"

ENTITY_TXT = "\n".join([
    "云汉芯城 股票简称", "上海云汉 机构", "深圳证券交易所 上市交易所",
    "BK0449 行业编码", "信息科技 行业大类", "上海市 省份", "上海市 城市",
    "电子元器件销售 主营业务", "平安银行 股票简称", "平安集团 机构",
    "深圳市 城市", "深圳市福田区 地址",
]) + "\n"
RELATION_TXT = "\n".join([
    "云汉芯城 所属机构 上海云汉", "云汉芯城 上市于 深圳证券交易所",
    "云汉芯城 具有行业编码 BK0449", "云汉芯城 属于行业大类 信息科技",
    "云汉芯城 位于省份 上海市", "云汉芯城 位于城市 上海市",
    "云汉芯城 主营业务为 电子元器件销售",
    "平安银行 所属机构 平安集团", "平安银行 位于城市 深圳市",
]) + "\n"

TEXT_2066 = ("云汉芯城是国内领先的电子元器件分销平台，云汉芯城成立于2011年，"
             "总部位于上海市松江区。近年来云汉芯城业务增长迅速。")
TEXT_2067 = ("云汉芯城隶属上海云汉，专注于电子元器件销售。云汉芯城位于上海市，"
             "云汉芯城包括电子元器件销售。平安银行所属机构为平安集团。")

# pid -> (文件名 -> 内容) 公共数据集
COMMON_FILES = {
    "stocks.txt": make_stocks(),
    **{f"detail/{s[0]}.txt": make_detail(s[0]) for s in STOCKS},
}
GRAPH_FILES = {"entity.txt": ENTITY_TXT, "relation.txt": RELATION_TXT}

CASES = {
    "1953": ["YHHX", "GZMT", "NOPE"],
    "2063": ["2", "4", "99"],
    "2064": ["云汉芯城", "深圳龙华"],
    "2065": ["云汉芯城 云汉芯城新设子公司"],
    "2066": ["****隶属于\n乐鑫科技隶属于乐鑫信息科技（上海）股份有限公司，属于信息传输、软件和信息技术服务业行业大类。",
             "不存在于****\n乐鑫科技隶属于乐鑫信息科技（上海）股份有限公司。"],
    "2067": ["云汉芯城\n上海云汉\n" + TEXT_2067],
    "2068": [""],
    "2069": ["上海云汉", "深圳市", "不存在实体"],
    "2127": ["YHHX", "NOPE"],
    "2128": ["YHHX", "NOPE"],
    "2129": ["YH", "ZZZ"],
    "2130": ["YHHX", "NOPE"],
    "2131": ["YHHX", "NOPE"],
    "2132": ["BK0449 20241228", "BK9999 20241228"],
    "2133": ["BK0449"],
    "2137": ["YHHX", "NOPE"],
    "2139": ["20241228"],
    "2140": ["20241228 上海市"],
}

def run_ac(pid, files, cases):
    """WSL g++ 编译 AC 代码，逐用例跑出 result.txt 内容。"""
    cpp = glob_cpp(pid)
    work = os.path.join(OUT, "_run", pid)
    os.makedirs(work, exist_ok=True)
    wcpp, wwork = WSL_ROOT(cpp), WSL_ROOT(work)
    exe = os.path.join(work, "prog")
    wexe = os.path.join(wwork, "prog")
    r = subprocess.run(["wsl", "bash", "-c",
                        f"cd {json.dumps(wwork, ensure_ascii=False)} && g++ -O1 -std=c++17 -w "
                        f"{json.dumps(wcpp, ensure_ascii=False)} -o prog 2>err.txt && echo OK || cat err.txt"],
                       capture_output=True, text=True, timeout=120)
    assert "OK" in r.stdout, f"compile {pid}: {r.stdout[:500]}"
    outs = []
    for inp in cases:
        # 清目录但保留 prog
        subprocess.run(["wsl", "bash", "-c",
                        f"cd {json.dumps(wwork, ensure_ascii=False)} && find . -maxdepth 1 -type f ! -name prog -delete && rm -rf detail"],
                        capture_output=True, text=True)
        for rel, content in files.items():
            p = os.path.join(work, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf-8", newline="").write(content)
        open(os.path.join(work, "input.txt"), "w", encoding="utf-8", newline="").write(inp)
        try:
            subprocess.run(["wsl", "bash", "-c",
                            f"cd {json.dumps(wwork, ensure_ascii=False)} && timeout 5 ./prog"],
                           capture_output=True, text=True, timeout=15)
        except subprocess.TimeoutExpired:
            pass
        rp = os.path.join(work, "result.txt")
        outs.append(open(rp, encoding="utf-8", errors="replace").read() if os.path.exists(rp) else "")
    return outs

def glob_cpp(pid):
    import glob as g
    fs = g.glob(os.path.join(CPP_DIR, f"编程_{pid}_*.cpp"))
    assert fs, pid
    return fs[0]

os.makedirs(OUT, exist_ok=True)

# ---------- 与 build_codesign.py 保持一致的 FNS 表（用于挖空骨架） ----------
FNS = {
    "2063": ["InitList", "ReadDetail", "ReadFile"],
    "2064": ["DeleteStock"],
    "2065": ["ModifyStock"],
    "2137": ["SequentialSearch", "GetASL"],
    "2127": ["BubbleSort", "BinarySearch", "GetASL"],
    "2128": ["InsertBST", "SearchBST", "GetASL"],
    "2129": ["BuildTree", "SearchPrefixNode", "GetASL"],
    "1953": ["SearchBTree", "InsertBTree", "GetASL"],
    "2130": ["Hash", "HTInsert", "SearchHash", "GetASL"],
    "2131": ["Hash", "ListInsert", "SearchHL", "GetASL"],
    "2139": ["FilterStocksByDate", "InsertSort"],
    "2140": ["FilterStocksByCityAndDate", "Partition", "QuickSort"],
    "2132": ["FilterStocks", "HeapAdjust", "CreatHeap"],
    "2133": ["Merge", "MergeSort"],
    "2066": ["BF", "EntityRecognition"],
    "2067": ["BF", "findAllMatches", "RelationExtraction"],
    "2068": ["LocateVex", "CreateAdjList", "CreateUDG", "PrintGraph"],
    "2069": ["findVex", "SearchByEntity"],
}

def make_skeleton(src, pid):
    """把学生函数定义替换为 TODO 桩，返回可编译骨架（括号配平定位，签名保留）。"""
    cuts = []  # (start, end, body)
    for name in FNS[pid]:
        pat = re.compile(r'^[ \t]*(?:[\w:<>*&\s]+?)\b' + re.escape(name) +
                         r'\s*\([^;{]*\)\s*(?:const\s*)?\{', re.M)
        for mm in pat.finditer(src):
            i = mm.end() - 1  # 函数体开括号
            depth = 0
            for j in range(i, len(src)):
                if src[j] == '{':
                    depth += 1
                elif src[j] == '}':
                    depth -= 1
                    if depth == 0:
                        sig = src[mm.start():i].rstrip()
                        is_void = "void" in sig.split("(")[0].split()
                        body = ("{ /* TODO: 在这里写你的实现 */ }" if is_void
                                else "{ /* TODO: 在这里写你的实现 */\n    return {};\n}")
                        cuts.append((mm.start(), j + 1, sig + " " + body))
                        break
    out, last = [], 0
    for a, b, rep in sorted(cuts):
        if a < last:  # 重叠（前一个已覆盖），跳过
            continue
        out.append(src[last:a]); out.append(rep); last = b
    out.append(src[last:])
    return "".join(out)

judge = {}
for pid, cases in CASES.items():
    files = dict(GRAPH_FILES if pid in ("2068", "2069") else COMMON_FILES)
    try:
        outs = run_ac(pid, files, cases)
    except AssertionError as e:
        print("!! COMPILE FAIL", pid, e)
        continue
    judge[pid] = {"files": files,
                  "cases": [{"input": c, "expect": o} for c, o in zip(cases, outs)]}
    # 生成挖空骨架并验证可编译
    skel = make_skeleton(open(cpp_path := glob_cpp(pid), encoding="utf-8").read(), pid)
    sw = os.path.join(OUT, "_run", pid + "_skel")
    os.makedirs(sw, exist_ok=True)
    wsp, wsw = WSL_ROOT(cpp_path), WSL_ROOT(sw)
    open(os.path.join(sw, "skel.cpp"), "w", encoding="utf-8", newline="").write(skel)
    r = subprocess.run(["wsl", "bash", "-c",
                        f"cd {json.dumps(wsw, ensure_ascii=False)} && "
                        f"g++ -O1 -std=c++17 -w skel.cpp -o skel 2>err.txt && echo OK || head -30 err.txt"],
                       capture_output=True, text=True, timeout=120)
    if "OK" not in r.stdout:
        print("!! SKELETON FAIL", pid, r.stdout[:400])
        judge[pid]["skeleton"] = None
    else:
        judge[pid]["skeleton"] = skel
    ok = sum(1 for o in outs if o.strip())
    print(pid, f"cases={len(cases)} nonempty={ok}", "| first:", repr(outs[0][:80]))

with open(os.path.join(OUT, "judge.js"), "w", encoding="utf-8") as f:
    f.write("window.JUDGE=" + json.dumps(judge, ensure_ascii=False) + ";")
print("written judge.js,", len(judge), "problems")

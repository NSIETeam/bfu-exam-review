# -*- coding: utf-8 -*-
"""舞动算法公开题库整理 + 相似题索引构建。

数据来源（原始响应由 REA/无头浏览器采集，放在临时目录 raw/ 下）：
  raw/topics_list.json        285 道公开编程题列表  GET /api/topic/getTopicsByPage/
  raw/topic_detail/<id>.json  编程题详情            GET /api/topic/getTopicById/<id>/
  raw/topic_know/<id>.json    题目对应算法知识点    GET /api/topic/getAlgorithmKnowledge/<id>/
  raw/mc_list.json            846 道公开选择题      GET /api/multipleChoiceDS/getQuestionsDS/
  raw/mc_detail/<id>.json     选择题详情（knowledge ids）GET /api/multipleChoiceDS/getQuestionDetailDS/<id>/
  raw/ds_tree.json            选择题知识点树        GET /api/multipleChoiceDS/getTopicTreeDS/
  raw/rel_all.json            实验题关联(39/840/850) GET /api/teach/experiment-question-relations/
  raw/cases/<id>.json         每题官方测试用例（平台判题回显采集）
  raw/algo_all.json           156 个算法知识点（含示例代码）  GET /api/algorithm/getAlgorithmByCatalogueId/<id>/
  raw/algo_q/<id>.json        每个算法的讲解条目（步骤/分析/代码/流程图）GET /api/algorithm/getQuestionByAlgorithmId/<id>/
  raw/algo_cat.json           算法目录名                    GET /api/algorithm/getCatalogue/

输出：
  src/wudong-bank/topics.json      285 题（题面 + 分类 + 相似题 + 关联知识点 la）
  src/wudong-bank/mc.json          843 题单选（+知识点 + 相似题 + la）
  src/wudong-bank/learn.json       156 个知识点讲解
  src/wudong-bank/experiments.json 实验题（C语言 16 / 课设 18 / 计组 13）
  src/wudong-bank/cases/<id>.json  每题官方测试用例
  quiz/wudong-bank.js              window.WD_BANK（前端按需加载）
  quiz/wudong-mc.js                window.WD_MC（前端按需加载）
  quiz/wudong-learn.js             window.WD_LEARN（前端按需加载）

用法：python scripts/wudong_bank_build.py [--raw DIR] [--flow DIR] [--skip-sim]
"""
import argparse, collections, glob, io, json, math, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "src", "wudong-bank")
QUIZ_DIR = os.path.join(ROOT, "quiz")

CATS = ["线性表", "栈和队列", "串与数组", "树和二叉树", "图", "查找", "排序", "综合应用"]

# 分类关键词（标题命中权重 4，题面 1）
CAT_KW = {
    "线性表": ["顺序表", "链表", "线性表", "双向", "循环链表", "多项式", "猴子选大王", "约瑟夫", "前插", "后插",
             "头插", "尾插", "集合的交", "集合的差", "有序表", "有序序列", "结点的交换", "正数和倒数"],
    "栈和队列": ["栈", "队列", "中缀", "后缀", "前缀", "括号", "表达式", "迷宫", "舞伴", "逆波兰", "回文",
              "进制", "杨辉", "滑动窗口", "单调栈", "BST序列", "出栈", "入栈", "入队", "出队", "栈顶", "队头"],
    "串与数组": ["串", "字符串", "BF", "KMP", "next", "子串", "模式匹配", "单词", "压缩", "Z字形", "Z 字形",
              "数组", "矩阵", "转置", "稀疏", "循环左移", "主元素", "分割", "重组", "重复", "最长有效括号",
              "字符", "后缀"],
    "树和二叉树": ["二叉树", "二叉链表", "二叉排序", "二叉搜索", "树", "哈夫曼", "线索", "先序", "中序", "后序",
              "层序", "叶子", "子树", "森林", "树的", "完全二叉树", "带权路径", "WPL", "递归查找最近公共祖先"],
    "图": ["图", "邻接", "顶点", "拓扑", "关键路径", "最短路径", "普里姆", "克鲁斯卡尔", "迪杰斯特拉", "弗洛伊德",
          "并查集", "连通", "六度", "环路", "环形链表", "网络延迟", "省份", "钥匙和房间", "路径存在", "简单路径",
          "Prim", "Kruskal", "Dijkstra", "Floyd", "生成树"],
    "查找": ["查找", "折半", "二分", "散列", "哈希", "B-树", "B树", "中位数", "第k", "第 k", "旋转排序",
           "第一个和最后", "第一个和最后一个", "监视哨", "索引"],
    "排序": ["排序", "冒泡", "插入排序", "选择排序", "希尔", "快排", "堆", "归并", "基数", "计数排序",
           "逆序对", "合并两个有序", "合并k个", "合并K个", "有序子序列合并", "插入排序", "堆排序"],
}

# 课设 18 题 → 公开题库相似题（按考点人工挑选，脚本校验 id 存在）
RELATED_DESIGN = {
    "2063": [193, 96, 3, 105],
    "2064": [6, 106, 152, 10],
    "2065": [98, 4, 3, 120],
    "2137": [56, 57, 4, 8],
    "2127": [58, 180, 231, 232],
    "2128": [59, 60, 61, 62],
    "1953": [63, 64, 65, 183],
    "2129": [125, 128, 156, 221],
    "2130": [65, 185, 186, 56],
    "2131": [185, 186, 65, 10],
    "2139": [84, 85, 86, 97],
    "2140": [88, 191, 234, 89],
    "2132": [90, 91, 92, 234],
    "2133": [93, 94, 16, 17],
    "2066": [26, 27, 125, 128],
    "2067": [26, 27, 28, 125],
    "2068": [44, 168, 172, 176],
    "2069": [167, 176, 49, 45],
}

# 手写代码 14 题（与 build_codesign.py HANDWRITTEN 顺序一致）→ 公开题库相似题
RELATED_HW = [
    [34, 35, 33, 163],
    [143, 162, 32, 144],
    [2, 240, 213, 10],
    [17, 138, 139, 235],
    [100, 6, 152, 157],
    [58, 180, 231, 232],
    [59, 61, 60, 62],
    [88, 191, 234, 189],
    [90, 91, 92, 234],
    [26, 27, 28, 29],
    [220, 129, 3, 4],
    [70, 71, 72, 73],
    [45, 49, 47, 48],
    [123, 81, 99, 111],
]

# 课设 18 题 → 知识点（算法名，脚本转成 algo id；未命中用相似题兜底；None 表示直接走兜底）
LEARN_CODE = {
    "2063": "顺序表的初始化", "2064": "顺序表的删除", "2065": "顺序表的查找",
    "2137": "顺序查找", "2127": "折半查找", "2128": "二叉排序树的递归查找",
    "1953": "B-树的查找", "2129": None, "2130": "散列表的查找", "2131": "散列表的查找",
    "2139": "直接插入排序", "2140": "快速排序", "2132": "堆排序", "2133": "归并排序",
    "2066": "BF算法", "2067": "BF算法", "2068": "采用邻接表表示法创建无向图",
    "2069": "采用邻接表表示法创建无向图",
}

# 手写代码 14 题（与 RELATED_HW 同序）→ 知识点算法名
LEARN_HW = [
    "统计二叉树的结点个数",     # 1 二叉树三连
    "复制二叉树",               # 2 交换左右子树
    "前插法创建单链表",         # 3 单链表逆置
    "链式有序表的合并",         # 4 合并两个有序链表
    "顺序表的删除",             # 5 顺序表逆置 + 删除
    "折半查找",                 # 6 折半查找
    "二叉排序树的插入",         # 7 BST 插入与查找
    "快速排序",                 # 8 快排 Partition
    "建初堆",                   # 9 堆排序
    "KMP算法",                  # 10 BF + KMP next
    None,                       # 11 稀疏矩阵三元组快速转置（暂无对应知识点）
    "循环队列的入队",           # 12 循环队列
    "采用邻接表表示图的深度优先搜索遍历",  # 13 图 DFS/BFS
    "表达式求值",               # 14 中缀转后缀
]

# 理论问答 135 题兜底规则（按顺序匹配，key 全部命中题干+选项+答案+解析才算命中）
QUIZ_RULES = [
    (("线索",), "遍历中序线索二叉树"),
    (("Dijkstra",), "迪杰斯特拉算法"),
    (("最小生成树",), "普里姆算法"),
    (("左右子树",), "复制二叉树"),
    (("相同", "二叉树"), "复制二叉树"),
    (("森林",), "复制二叉树"),
    (("NodeCount",), "统计二叉树的结点个数"),
    (("结点个数",), "统计二叉树的结点个数"),
    (("高度",), "计算二叉树的深度"),
    (("深度", "二叉树"), "计算二叉树的深度"),
    (("哈夫曼",), "构造哈夫曼树"),
    (("二叉排序树",), "二叉排序树的创建"),
    (("先序", "中序"), "先序遍历的顺序建立二叉链表"),
    (("邻接表",), "采用邻接表表示法创建无向图"),
    (("邻接矩阵",), "采用邻接矩阵表示法创建无向网"),
    (("完全图",), "采用邻接矩阵表示法创建无向网"),
    (("散列",), "散列表的查找"),
    (("哈希",), "散列表的查找"),
    (("逆置", "链表"), "前插法创建单链表"),
    (("循环队列",), "循环队列的入队"),
    (("队列",), "循环队列的初始化"),
    (("进栈",), "顺序栈的入栈"),
    (("出栈",), "顺序栈的出栈"),
    (("入栈",), "顺序栈的入栈"),
    (("出队",), "循环队列的入队"),
    (("入队",), "循环队列的入队"),
    (("顺序表", "插入"), "顺序表的插入"),
    (("顺序表", "删除"), "顺序表的删除"),
    (("next",), "计算next函数值"),
    (("模式串",), "KMP算法"),
    (("关键路径",), "关键路径算法"),
    (("拓扑",), "拓扑排序"),
    (("最短路径",), "迪杰斯特拉算法"),
    (("遍历",), "深度优先搜索遍历连通图"),
    (("冒泡",), "冒泡排序"),
    (("希尔",), "希尔排序"),
    (("归并",), "归并排序"),
    (("基数",), "基数排序"),
    (("折半",), "折半查找"),
    (("二分",), "折半查找"),
    (("堆",), "建初堆"),
    (("二叉树",), "统计二叉树的结点个数"),
    (("栈",), "顺序栈的初始化"),
]

# 知识点 path 末段与算法名的差异
ALGO_ALIAS = {
    "计算 next 函数值": "计算next函数值",
    "计算 next 函数修正值": "计算next函数修正值",
    "Hanoi 塔问题的递归算法": "Hanoi塔问题的递归算法",
    "B - 树的查找": "B-树的查找",
    "B - 树的插入": "B-树的插入",
    "循环队列的出队": "循坏队列的出队",
}


def norm_name(s):
    return re.sub(r"\s+", "", s or "")


def load(p, default=None):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


# ---------------- 分词 / TF-IDF 相似度 ----------------
def tokens(s):
    s = (s or "").lower()
    s = re.sub(r"<[^>]+>", " ", s)
    out = []
    for m in re.finditer(r"[a-z]{2,}|[0-9]+", s):
        out.append(m.group(0))
    for run in re.findall(r"[\u4e00-\u9fff]+", s):
        if len(run) == 1:
            out.append(run)
        for i in range(len(run) - 1):
            out.append(run[i:i + 2])
    return out


def build_vectors(docs):
    n = len(docs)
    df = collections.Counter()
    for d in docs:
        for w in set(d):
            df[w] += 1
    idf = {w: math.log((n + 1) / (c + 1)) + 1 for w, c in df.items()}
    vecs = []
    for d in docs:
        tf = collections.Counter(d)
        v = {w: (1 + math.log(c)) * idf[w] for w, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({w: x / norm for w, x in v.items()})
    return vecs


def cosine(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(w, 0.0) for w, x in a.items())


def topk(i, vecs, k, valid=None, min_score=0.02):
    res = []
    for j in range(len(vecs)):
        if j == i:
            continue
        if valid is not None and not valid[j]:
            continue
        s = cosine(vecs[i], vecs[j])
        if s >= min_score:
            res.append((s, j))
    res.sort(reverse=True)
    return res[:k]


# ---------------- 主流程 ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=os.environ.get("WD_RAW", r"C:/Users/admin/AppData/Local/Temp/wd_bank"))
    ap.add_argument("--flow", default=os.environ.get("WD_FLOW", r"C:/Users/admin/AppData/Local/Temp/wd_flow/webp"),
                    help="解析后的流程图 webp 目录（文件名 <原图名>.webp）")
    ap.add_argument("--skip-sim", action="store_true")
    a = ap.parse_args()
    raw = a.raw
    os.makedirs(os.path.join(OUT_DIR, "cases"), exist_ok=True)
    os.makedirs(QUIZ_DIR, exist_ok=True)

    # ===== 1. 公开编程题 285 =====
    tl = load(os.path.join(raw, "topics_list.json"), [])
    assert len(tl) == 285, "topics_list.json 应有 285 题，实际 %d" % len(tl)
    kn = {}
    for x in tl:
        d = load(os.path.join(raw, "topic_know", "%s.json" % x["id"]), {})
        path = (((d or {}).get("data") or {}).get("data") or {}).get("path") or ""
        if path:
            kn[str(x["id"])] = path

    def classify(title, desc, path):
        if path:
            seg = path.split(" / ")[0].strip()
            m = {"串、数组和广义表": "串与数组", "栈和队列": "栈和队列", "线性表": "线性表",
                 "树和二叉树": "树和二叉树", "图": "图", "查找": "查找", "排序": "排序"}
            if seg in m:
                return m[seg]
        score = collections.Counter()
        for cat, kws in CAT_KW.items():
            for kw in kws:
                k = kw.lower()
                score[cat] += 4 * title.lower().count(k) + desc.lower().count(k)
        best, sc = score.most_common(1)[0]
        return best if sc > 0 else "综合应用"

    topics = []
    for x in tl:
        tid = str(x["id"])
        desc = (x.get("desc") or "").strip()
        topics.append({
            "id": x["id"], "title": x["title"].strip(), "cat": classify(x["title"], desc, kn.get(tid, "")),
            "deg": int(x.get("degree") or 0), "acc": int(x.get("pass_number") or 0),
            "sub": int(x.get("sub_number") or 0), "kn": kn.get(tid, ""),
            "desc": desc, "inf": (x.get("input_format") or "").strip(), "outf": (x.get("output_format") or "").strip(),
            "ie": (x.get("input_example") or "").strip(), "oe": (x.get("output_example") or "").strip(),
            "nr": (x.get("number_range") or "").strip(), "tl": x.get("time_limit") or "1s",
            "ml": x.get("memory_limit") or "128MB",
        })

    # ===== 2. 公开选择题 846（排除 3 道多选）=====
    mcl = load(os.path.join(raw, "mc_list.json"), [])
    if isinstance(mcl, dict):
        mcl = mcl.get("data") or []
    if not mcl:
        mcl = load(r"C:/Users/admin/AppData/Local/Temp/wd_api2/ds_questions.json", {}).get("data", [])
    assert len(mcl) == 846, "mc_list 应有 846 题，实际 %d" % len(mcl)
    tree = load(os.path.join(raw, "ds_tree.json"), {})
    tree = (tree or {}).get("data") or {}
    tree = tree.get("data") if isinstance(tree.get("data"), list) else []
    idpath = {}

    def walk(nodes, prefix):
        for n in nodes:
            if not isinstance(n, dict):
                continue
            nm = n.get("name") or ""
            p = (prefix + " / " + nm) if prefix else nm
            idpath[int(n["id"])] = p
            walk(n.get("children") or [], p)

    walk(tree, "")
    mc = []
    mult_ids = set()
    for x in mcl:
        det = load(os.path.join(raw, "mc_detail", "%s.json" % x["id"]), {}) or {}
        dd = det.get("data") or {}
        if dd.get("is_multiple"):
            mult_ids.add(x["id"])
            continue
        ans = str(x.get("correct_answer") or "").strip().upper()
        if ans not in ("A", "B", "C", "D"):
            mult_ids.add(x["id"])
            continue
        tids = dd.get("topic_ids") or []
        kp = idpath.get(int(tids[0]), "") if tids else ""
        sub = int(x.get("submission_count") or 0)
        acc = int(round(float(x.get("pass_rate") or 0) * sub / 100.0)) if sub else 0
        mc.append({
            "id": x["id"], "title": (x.get("title") or "").strip(),
            "q": (x.get("description") or "").strip(), "o": [str(o) for o in x["options"]],
            "a": "ABCD".index(ans), "e": (x.get("explanation") or "").strip(),
            "c": (x.get("category") or "").strip(), "k": kp, "d": (x.get("difficulty") or "").strip(),
            "acc": acc, "sub": sub,
        })

    # ===== 3. 相似题：TF-IDF 余弦 =====
    if not a.skip_sim:
        docs = []
        for t in topics:
            parts = [t["title"]] * 3 + [t["desc"], t["inf"], t["outf"], t["nr"]]
            if t["kn"]:
                parts = [t["kn"]] * 3 + parts
            docs.append(tokens(" ".join(parts)))
        vecs = build_vectors(docs)
        id2i = {t["id"]: i for i, t in enumerate(topics)}
        for i, t in enumerate(topics):
            t["sim"] = [topics[j]["id"] for _, j in topk(i, vecs, 6)]

        mdocs = []
        for q in mc:
            parts = [q["title"]] * 2 + [q["q"], " ".join(q["o"]), q["e"], q["c"]] * 1
            if q["k"]:
                parts = [q["k"]] * 3 + parts
            mdocs.append(tokens(" ".join(parts)))
        mvecs = build_vectors(mdocs)
        for i, q in enumerate(mc):
            q["sim"] = [mc[j]["id"] for _, j in topk(i, mvecs, 5)]
    for t in topics:
        t.setdefault("sim", [])
    for q in mc:
        q.setdefault("sim", [])

    # ===== 3b. 知识点讲解：156 个算法（步骤 / 分析 / 代码 / 流程图）=====
    algos = load(os.path.join(raw, "algo_all.json"), [])
    assert len(algos) == 156, "algo_all.json 应有 156 个算法，实际 %d" % len(algos)
    cats = {int(c["id"]): c["name"] for c in (load(os.path.join(raw, "algo_cat.json"), {}) or {}).get("data", [])}
    flow_dir = os.path.abspath(a.flow)
    learn = []
    for al in algos:
        aid = int(al["id"])
        qs = (load(os.path.join(raw, "algo_q", "%d.json" % aid), {}) or {}).get("data") or []
        parts = {}
        for it in qs:
            t = (it.get("title") or "").strip()
            for kw in ("题目描述", "算法步骤", "算法代码", "算法分析", "算法流程图"):
                if t.endswith(kw):
                    body = (it.get("ans") or "").replace("\r\n", "\n").strip()
                    if body.startswith("#"):
                        body = body.split("\n", 1)[1].strip() if "\n" in body else ""
                    parts[kw] = body
        imgs = []
        for alt, url in re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", parts.get("算法流程图", "")):
            url = url.strip()
            base = os.path.splitext(os.path.basename(url))[0]
            local = os.path.join(flow_dir, base + ".webp")
            if os.path.exists(local):
                imgs.append([alt.strip() or "算法流程图", "wd-flow/" + base + ".webp"])
            elif url.startswith("http") and "dancing.zksys.cn" in url:
                pass  # 原图 404 / 未收录，跳过
        L = {"id": aid, "name": (al.get("name") or "").strip(), "cat": cats.get(int(al.get("catalogue_id") or 0), ""),
             "code": (al.get("code") or "").replace("\r\n", "\n").strip()}
        if parts.get("题目描述"):
            L["desc"] = parts["题目描述"]
        if parts.get("算法步骤"):
            L["steps"] = parts["算法步骤"]
        if parts.get("算法分析"):
            L["ana"] = parts["算法分析"]
        if parts.get("算法代码"):
            L["sample"] = parts["算法代码"]
        if imgs:
            L["imgs"] = imgs
        learn.append(L)

    name2id = {}
    by_len = []
    for L in learn:
        nn = norm_name(L["name"])
        if nn and nn not in name2id:
            name2id[nn] = L["id"]
            by_len.append((nn, L["id"]))
    by_len.sort(key=lambda x: -len(x[0]))

    def algo_by_path(path):
        last = (path or "").split(" / ")[-1].strip()
        last = ALGO_ALIAS.get(last, last)
        return name2id.get(norm_name(last))

    def algo_by_text(title, body=""):
        nt = norm_name(title)
        for nn, i in by_len:
            if len(nn) >= 2 and nn in nt:
                return i
        nb = norm_name(body)
        best = None
        for nn, i in by_len:
            if len(nn) >= 3 and nn in nb:
                if best is None or len(nn) > best[0]:
                    best = (len(nn), i)
        return best[1] if best else None

    tla = {}
    for t in topics:
        aid = algo_by_path(t["kn"]) if t["kn"] else None
        if not aid:
            aid = algo_by_text(t["title"], t["desc"][:500])
        tla[t["id"]] = aid
    mla = {}
    for q in mc:
        aid = algo_by_text(q["title"], " ".join([q["q"]] + q["o"] + [q["e"]]))
        mla[q["id"]] = aid
    direct_t = sum(1 for v in tla.values() if v)
    direct_m = sum(1 for v in mla.values() if v)
    # 兜底：沿相似题邻居传播（最多 3 轮）
    for _ in range(3):
        changed = 0
        for t in topics:
            if tla[t["id"]]:
                continue
            for sid in t["sim"]:
                if tla.get(sid):
                    tla[t["id"]] = tla[sid]
                    changed += 1
                    break
        for q in mc:
            if mla[q["id"]]:
                continue
            for sid in q["sim"]:
                if mla.get(sid):
                    mla[q["id"]] = mla[sid]
                    changed += 1
                    break
        if not changed:
            break
    for t in topics:
        t["la"] = tla.get(t["id"]) or 0
    for q in mc:
        q["la"] = mla.get(q["id"]) or 0

    # 课设 18 / 手写 14 / 理论问答 135 → 知识点（人工表 + 规则 + 相似题兜底）
    learn_code = {}
    for pid, nm in LEARN_CODE.items():
        aid = name2id.get(norm_name(nm)) if nm else None
        assert (nm is None) or aid, ("LEARN_CODE 未知知识点", pid, nm)
        if not aid:
            for tid in RELATED_DESIGN[pid]:
                if tla.get(tid):
                    aid = tla[tid]
                    break
        learn_code[pid] = aid or 0
    learn_hw = []
    assert len(LEARN_HW) == len(RELATED_HW), "LEARN_HW 数量应与 RELATED_HW 一致"
    for i, nm in enumerate(LEARN_HW):
        aid = name2id.get(norm_name(nm)) if nm else None
        assert (nm is None) or aid, ("LEARN_HW 未知知识点", i, nm)
        if not aid:
            for tid in RELATED_HW[i]:
                if tla.get(tid):
                    aid = tla[tid]
                    break
        learn_hw.append(aid or 0)
    quiz_rule_ids = []
    for kws, nm in QUIZ_RULES:
        aid = name2id.get(norm_name(nm))
        assert aid, ("QUIZ_RULES 未知知识点", nm)
        quiz_rule_ids.append((kws, aid))
    learn_quiz = {}
    try:
        bank = load(os.path.join(ROOT, "src", "stem-quiz", "data", "bank.json"), [])
        nq = 0
        for q in bank:
            if q.get("sub") != "数据结构":
                continue
            nq += 1
            qid = "q%s_%s_%s" % (q["paper"], q["sec"], q["n"])
            txt = " ".join([q.get("q") or ""] + [str(x) for x in (q.get("o") or [])] + [str(q.get("a") or ""), q.get("e") or ""])
            aid = algo_by_text(q.get("q") or "", txt)
            if not aid:
                for kws, a2 in quiz_rule_ids:
                    if all(k in txt for k in kws):
                        aid = a2
                        break
            if aid:
                learn_quiz[qid] = aid
        print("learn: %d 知识点 | 关联题数 topics %d/%d(直接%d) mc %d/%d(直接%d) quiz %d/%d | code %d/18 hw %d/14" % (
            len(learn), sum(1 for t in topics if t["la"]), len(topics), direct_t,
            sum(1 for q in mc if q["la"]), len(mc), direct_m, len(learn_quiz), nq,
            sum(1 for v in learn_code.values() if v), sum(1 for v in learn_hw if v)))
    except Exception as e:
        print("learn quiz mapping skipped:", e)

    # ===== 4. 课设 18 题 / 手写 14 题 → 公开题库相似题 =====
    valid = {t["id"] for t in topics}
    rel = {}
    for pid, ids in RELATED_DESIGN.items():
        bad = [x for x in ids if x not in valid]
        assert not bad, (pid, bad)
        rel[pid] = ids
    rel_hw = []
    for ids in RELATED_HW:
        bad = [x for x in ids if x not in valid]
        assert not bad, bad
        rel_hw.append(ids)

    # ===== 5. 实验题（39 C语言 16 / 840 课设 18 / 850 计组 13）=====
    relall = load(os.path.join(raw, "rel_all.json"), {})
    if not relall:
        relall = load(r"C:/Users/admin/AppData/Local/Temp/wd_api2/rel39.json", {})
    exps = []
    for r in relall.get("data", []):
        qd = r.get("question_detail") or {}
        exps.append({
            "exp": r.get("experiment_id"), "qid": qd.get("id") or r.get("question_id"),
            "seq": r.get("sequence"), "score": r.get("score"),
            "title": qd.get("title"), "desc": qd.get("desc"),
            "inf": qd.get("input_format"), "outf": qd.get("output_format"),
            "nr": qd.get("number_range"), "deg": qd.get("degree"),
            "tl": qd.get("time_limit"), "ml": qd.get("memory_limit"),
            "mode": qd.get("code_mode"), "src": qd.get("source"),
            "tags": qd.get("tags") or [], "examples": qd.get("examples") or [],
            "tpl": qd.get("code_templates"),
        })
    assert len(exps) == 47, "实验题应为 47，实际 %d" % len(exps)

    # ===== 6. 官方测试用例 =====
    ncase = 0
    cases_meta = {}
    for t in topics:
        srcp = os.path.join(raw, "cases", "%s.json" % t["id"])
        d = load(srcp)
        if not d or not d.get("cases"):
            continue
        cases = [{"input": c.get("input", ""), "expect": c.get("expect", "")} for c in d["cases"]]
        out = {"id": t["id"], "title": t["title"], "test_number": d.get("test_number") or len(cases),
               "cases": cases}
        with io.open(os.path.join(OUT_DIR, "cases", "%s.json" % t["id"]), "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        cases_meta[str(t["id"])] = len(cases)
        t["nc"] = len(cases)
        ncase += len(cases)

    # ===== 7. 写出 =====
    with io.open(os.path.join(OUT_DIR, "topics.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(topics, f, ensure_ascii=False, indent=0)
    with io.open(os.path.join(OUT_DIR, "mc.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(mc, f, ensure_ascii=False, indent=0)
    with io.open(os.path.join(OUT_DIR, "experiments.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(exps, f, ensure_ascii=False, indent=0)
    with io.open(os.path.join(OUT_DIR, "related.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"design": rel, "hw": rel_hw, "cases": cases_meta,
                   "learn": {"code": learn_code, "hw": learn_hw, "quiz": learn_quiz}}, f, ensure_ascii=False)
    with io.open(os.path.join(OUT_DIR, "learn.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(learn, f, ensure_ascii=False, indent=0)

    with io.open(os.path.join(QUIZ_DIR, "wudong-learn.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("window.WD_LEARN=")
        json.dump({"n": len(learn), "list": learn}, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    bank_js = {"n": len(topics), "cats": CATS, "list": topics, "rel": rel, "hw": rel_hw}
    with io.open(os.path.join(QUIZ_DIR, "wudong-bank.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("window.WD_BANK=")
        json.dump(bank_js, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    with io.open(os.path.join(QUIZ_DIR, "wudong-mc.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("window.WD_MC=")
        json.dump(mc, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    # ===== 8. 统计 =====
    print("topics", len(topics), "mc", len(mc), "(multi excluded %d)" % len(mult_ids), "experiments", len(exps))
    print("categories", dict(collections.Counter(t["cat"] for t in topics)))
    print("mc categories", dict(collections.Counter(q["c"] for q in mc)))
    print("cases: %d 题 / %d 用例" % (len(cases_meta), ncase),
          "| 无测试数据:", [t["id"] for t in topics if str(t["id"]) not in cases_meta][:20])
    print("js sizes: bank %.0fKB mc %.0fKB learn %.0fKB" % (
        os.path.getsize(os.path.join(QUIZ_DIR, "wudong-bank.js")) / 1024.0,
        os.path.getsize(os.path.join(QUIZ_DIR, "wudong-mc.js")) / 1024.0,
        os.path.getsize(os.path.join(QUIZ_DIR, "wudong-learn.js")) / 1024.0))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

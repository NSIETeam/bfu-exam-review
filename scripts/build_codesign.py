# -*- coding: utf-8 -*-
"""构建 数据结构课程设计练习站 quiz/codesign.html
数据源：
  舞动算法导出/scrape/desc_01..18.txt  题面
  舞动算法导出/数据结构26秋-课程设计_提交包/.../编程_*.cpp  参考答案（已通过 80/80）
"""
import re, os, json, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(ROOT), "舞动算法导出")
CPP_DIR = os.path.join(SRC, "数据结构26秋-课程设计_提交包", "数据结构26秋", "240205606_瞿铭")
SCRAPE = os.path.join(SRC, "scrape")

# (order, pid, 题目文件名关键, 组, 一句话考点)
PROBLEMS = [
    (1,  "2063", "股票基本信息的存储",       "list",  "顺序表初始化＋文件解析（# 分段、冒号取值、\\r 清理）"),
    (2,  "2064", "股票基本信息的删除",       "list",  "顺序表删除＋元素前移＋深拷贝 detail"),
    (3,  "2065", "股票基本信息的修改",       "list",  "顺序表按简称定位＋字段修改＋回写文件"),
    (4,  "2137", "基于顺序查找的股票信息查找", "search", "顺序查找＋ ASL 计算"),
    (5,  "2127", "基于折半查找的股票信息查找", "search", "先排序再折半＋递归折半＋ASL"),
    (6,  "2128", "基于二叉排序树的股票信息查找","search", "BST 插入/查找＋平均查找长度"),
    (7,  "1953", "基于B树的股票信息查找",    "search", "B-树查找＋插入分裂＋ASL"),
    (8,  "2129", "基于字典树的股票信息查找",  "search", "Trie 建树＋前缀定位＋ASL"),
    (9,  "2130", "基于开放地址法的股票信息散列查找","search","散列函数＋线性探测插入/查找＋ASL"),
    (10, "2131", "基于链地址法的股票信息散列查找","search","链地址法插入/查找＋ASL"),
    (11, "2139", "基于直接插入排序的股票成交量统计","sort","筛选＋直接插入排序"),
    (12, "2140", "基于快速排序的股票交易量统计", "sort", "Partition＋递归快排"),
    (13, "2132", "基于堆排序的股票成交量统计",  "sort",  "筛调整 HeapAdjust＋自底向上建堆"),
    (14, "2133", "基于归并排序的股票成交量统计", "sort", "Merge＋二路归并递归"),
    (15, "2066", "基于规则的股票信息实体识别",  "graph", "BF 串匹配＋规则实体识别"),
    (16, "2067", "基于规则的股票信息关系抽取",  "graph", "多位置 BF 匹配＋关系抽取"),
    (17, "2068", "基于邻接表的股票知识图谱构建","graph", "顶点定位＋邻接表建图＋输出"),
    (18, "2069", "基于知识图谱的股票推荐",     "graph", "图中定位实体＋邻接关系推荐"),
]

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

def find_cpp(pid):
    fs = glob.glob(os.path.join(CPP_DIR, f"编程_{pid}_*.cpp"))
    assert fs, pid
    return fs[0]

def extract_fn(src, name):
    """同名函数的全部定义（递归版+包装版都收），按出现顺序拼接。"""
    out = []
    pat = re.compile(r'^[ \t]*(?:[\w:<>*&\s]+?)\b' + re.escape(name) +
                     r'\s*\([^;{]*\)\s*(?:const\s*)?\{', re.M)
    for m in pat.finditer(src):
        i = m.end() - 1
        depth = 0
        for j in range(i, len(src)):
            if src[j] == '{': depth += 1
            elif src[j] == '}':
                depth -= 1
                if depth == 0:
                    start = m.start()
                    while start > 0 and src[start-1] != '\n': start -= 1
                    out.append(src[start:j+1])
                    break
    if not out:
        return None
    seen, uniq = set(), []
    for x in out:
        if x not in seen:
            seen.add(x); uniq.append(x)
    return "\n\n".join(uniq)

# 包装函数依赖的文件内部辅助函数，拼到对应题答案末尾
EXTRA = {
    ("2140", "QuickSort"): "static void quickRec(SortList& SL, int low, int high, int& kcn, int& rmn) {\n    if (low >= high) return;\n    int p = Partition(SL, low, high, kcn, rmn);\n    quickRec(SL, low, p - 1, kcn, rmn);\n    quickRec(SL, p + 1, high, kcn, rmn);\n}",
}

CHROME = ("编程题", "简单", "中等", "困难", "实验已结束", "算法小精灵",
          "问题描述", "填入测试用例", "测试用例", "测试结果", "用例 1", "用例 2",
          "清空", "填一组关键参数，点「运行」会依次跑完所有用例",
          "代码", "语言", "重置", "题目", "我的提交", "返回")

def parse_desc(n):
    txt = open(os.path.join(SCRAPE, f"desc_{n:02d}.txt"), encoding="utf-8-sig").read()
    lines = [l.rstrip() for l in txt.splitlines()]
    # 标题 = 第一个非空行
    title = next(l for l in lines if l.strip())
    body, keep = [], False
    for l in lines:
        s = l.strip()
        if s == "任务描述": keep = True
        if s.startswith("代码") or s == "测试用例": keep = False
        if keep and s and s not in CHROME and s not in ("示例 1", "示例 2"):
            body.append(l)
    # 去尾部杂项
    while body and (body[-1].strip() in ("", "参数", "返回值", "+")): body.pop()
    return title, "\n".join(body).strip()

problems = []
for order, pid, fname, group, hint in PROBLEMS:
    title, desc = parse_desc(order)
    assert fname in title, (order, fname, title)
    src = open(find_cpp(pid), encoding="utf-8").read()
    fns = []
    for name in FNS[pid]:
        sol = extract_fn(src, name)
        assert sol, (pid, name)
        ex = EXTRA.get((pid, name))
        if ex and ex not in sol:
            sol = sol + "\n\n" + ex
        # 签名行 = 函数定义首行到 ')' （可能跨行，取定义文本首行至第一处 '{' 前）
        head = sol.split("{", 1)[0].rstrip()
        fns.append({"name": name, "sig": head, "solution": sol})
    problems.append({"order": order, "pid": pid, "title": fname,
                     "group": group, "hint": hint, "desc": desc, "fns": fns})

problems.sort(key=lambda p: p["order"])

# ---------------- 手写代码冲刺（期末最后一道大题重点） ----------------
HANDWRITTEN = [
 {"t":"二叉树三连：结点数 / 叶子数 / 深度（递归）","k":"二叉树·递归","star":3,
  "q":"设二叉链表结点为 BiTNode{data, lchild, rchild}。分别写出：①统计结点总数；②统计叶子结点数；③求二叉树深度的递归算法。北林明确要求：递归不写记零分。",
  "a":"int Count(BiTree T){\n    if(!T) return 0;\n    return Count(T->lchild)+Count(T->rchild)+1;\n}\nint Leaf(BiTree T){\n    if(!T) return 0;\n    if(!T->lchild && !T->rchild) return 1;\n    return Leaf(T->lchild)+Leaf(T->rchild);\n}\nint Depth(BiTree T){\n    if(!T) return 0;\n    int l=Depth(T->lchild), r=Depth(T->rchild);\n    return (l>r?l:r)+1;\n}",
  "tip":"三题同一个骨架：空树返回边界值，否则『左 + 右 + 当前』。叶子数多写一个判左右子树均空的边界。深度取 max 后别忘了 +1。"},
 {"t":"交换左右子树（镜像）＋ 先序输出","k":"二叉树·递归","star":2,
  "q":"写递归算法将二叉树所有结点的左右子树互换，并给出镜像后的先序遍历序列与原序列的关系。",
  "a":"void Swap(BiTree &T){\n    if(!T) return;\n    Swap(T->lchild); Swap(T->rchild);\n    BiTree t=T->lchild; T->lchild=T->rchild; T->rchild=t;\n}",
  "tip":"参数用引用 BiTree &T（教材用指针型 &）。镜像后先序序列 = 原树的中序逆序？不对——镜像后先序 = 原树『根右左』序列。常考笔答。"},
 {"t":"单链表逆置（就地，带头结点）","k":"链表","star":3,
  "q":"对带头结点的单链表 L 写出就地逆置算法（不申请新结点），并说明算法复杂度。",
  "a":"void Reverse(LinkList &L){\n    LNode *p=L->next, *q;\n    L->next=NULL;\n    while(p){\n        q=p->next;        // 暂存后继\n        p->next=L->next;  // 头插\n        L->next=p;\n        p=q;\n    }\n}",
  "tip":"核心是『摘下→头插』三步。手写时先画 3 个结点模拟一遍再落笔。O(n) 时间 O(1) 空间。"},
 {"t":"两个有序链表合并为一个有序链表","k":"链表","star":3,
  "q":"已知 La、Lb 递增有序（带头结点），合并成 Lc 仍递增有序，要求不申请新结点、利用原表空间。",
  "a":"void Merge(LinkList &La, LinkList &Lb, LinkList &Lc){\n    LNode *pa=La->next,*pb=Lb->next,*pc=La;\n    Lc=La; free(Lb->node_unused=0); // Lb 头结点可释放\n    while(pa && pb){\n        if(pa->data<=pb->data){pc->next=pa;pc=pa;pa=pa->next;}\n        else{pc->next=pb;pc=pb;pb=pb->next;}\n    }\n    pc->next = pa?pa:pb;\n}",
  "tip":"对比归并排序的 Merge：同样的双指针比较。注意最后把剩余链整体挂上，别逐个搬。"},
 {"t":"顺序表：逆置 ＋ 删除第 i 个元素","k":"顺序表","star":2,
  "q":"①就地逆置顺序表 SqList{elem[], length}；②删除第 i 个元素并由后向前移动补齐。给出最坏比较/移动次数。",
  "a":"void Reverse(SqList &L){\n    for(int i=0;i<L.length/2;i++){\n        int t=L.elem[i]; L.elem[i]=L.elem[L.length-1-i]; L.elem[L.length-1-i]=t;\n    }\n}\nbool Delete_i(SqList &L, int i, int &e){\n    if(i<1||i>L.length) return false;\n    e=L.elem[i-1];\n    for(int j=i;j<L.length;j++) L.elem[j-1]=L.elem[j];\n    L.length--;\n    return true;\n}",
  "tip":"北林卷 2026 春考过顺序表插入/删除+最坏移动次数：删除第 1 个移动 n−1 个，插入到第 1 位移动 n 个。注意教材 1-based 下标与循环起点的对应。"},
 {"t":"折半查找：迭代 ＋ 递归","k":"查找","star":3,
  "q":"对升序顺序表写折半查找，返回位置（0 表示失败），要求给出迭代版和递归版。",
  "a":"int BinSearch(SqList L, int key){\n    int low=1, high=L.length;\n    while(low<=high){\n        int mid=(low+high)/2;\n        if(L.elem[mid]==key) return mid;\n        if(L.elem[mid]>key) high=mid-1; else low=mid+1;\n    }\n    return 0;\n}\nint BinRec(SqList L, int key, int low, int high){\n    if(low>high) return 0;\n    int mid=(low+high)/2;\n    if(L.elem[mid]==key) return mid;\n    if(L.elem[mid]>key) return BinRec(L,key,low,mid-1);\n    return BinRec(L,key,mid+1,high);\n}",
  "tip":"两个易错点：循环条件是 <= 不是 <；失败返回 0（教材 1-based）。手算 ASL：成功查找最多 ⌊log2 n⌋+1 次。"},
 {"t":"BST 插入与查找","k":"查找","star":3,
  "q":"写出 BST 的插入算法（递归）与查找算法，并说明对同一序列不同插入顺序得到不同树形。",
  "a":"BSTNode* Insert(BSTree &T, int k){\n    if(!T){ T=new BSTNode{k,NULL,NULL}; return T; }\n    if(k<T->key) Insert(T->lchild,k);\n    else if(k>T->key) Insert(T->rchild,k);\n    return T;\n}\nBSTNode* Search(BSTree T, int k){\n    if(!T || T->key==k) return T;\n    return k<T->key ? Search(T->lchild,k) : Search(T->rchild,k);\n}",
  "tip":"插入必发生在叶子上（新结点总是叶子）。2026 春卷考了 BST 查找路径与比较次数。"},
 {"t":"快排：一趟 Partition 手写","k":"排序","star":3,
  "q":"写出快排的一次划分 Partition（以 low 元素为枢轴），并手算序列 {49,38,65,97,13,27} 一趟后的结果。",
  "a":"int Partition(int a[], int low, int high){\n    int pivot=a[low];\n    while(low<high){\n        while(low<high && a[high]>=pivot) high--;\n        a[low]=a[high];\n        while(low<high && a[low]<=pivot) low++;\n        a[high]=a[low];\n    }\n    a[low]=pivot;\n    return low;\n}",
  "tip":"严蔚敏版用『挖坑填坑』：先保存 pivot，右找小填左坑，左找大填右坑，最后枢轴入位。手算 49,38,65,97,13,27 一趟 → {27,38,13,49,97,65}。"},
 {"t":"堆排序：建大根堆 ＋ 一次筛选","k":"排序","star":3,
  "q":"写出大根堆的筛选算法 HeapAdjust，并说明建堆从哪个结点开始、对 n=8 需调用多少次。",
  "a":"void HeapAdjust(int a[], int s, int m){ // a[1..m]，s 为待筛结点\n    int rc=a[s];\n    for(int j=2*s; j<=m; j*=2){\n        if(j<m && a[j]<a[j+1]) j++;      // 取较大孩子\n        if(rc>=a[j]) break;\n        a[s]=a[j]; s=j;\n    }\n    a[s]=rc;\n}\n// 建堆：for(i=n/2; i>=1; i--) HeapAdjust(a,i,n);",
  "tip":"建堆从最后一个非叶子 ⌊n/2⌋ 开始逆序筛选。2026 春卷考了『建堆后前两趟输出』的手算。数组下标从 1 开始是教材口径。"},
 {"t":"串：BF 匹配 ＋ KMP next 手算","k":"串","star":3,
  "q":"①写出 BF 算法 Index；②手算 T=\"abaabcac\" 的 next 与 nextval 数组。",
  "a":"int BF(SString S, SString T, int pos){\n    int i=pos, j=1;\n    while(i<=S[0] && j<=T[0]){\n        if(S[i]==T[j]){i++;j++;}\n        else {i=i-j+2; j=1;}   // i 回退到本趟起点下一格\n    }\n    if(j>T[0]) return i-T[0];\n    return 0;\n}\n// next(教材口径)：next[1]=0, next[j]=P[1..j-1]的border+1\n// abaabcac -> next: 0 1 1 2 3 3 1 2 / nextval: 0 1 0 1 0 3 0 2",
  "tip":"BF 核心一行 i=i-j+2。next 手算逐位写『前 j−1 个字符的最长相等前后缀+1』，next[2] 恒为 1。"},
 {"t":"稀疏矩阵三元组快速转置","k":"数组","star":2,
  "q":"写出三元组表稀疏矩阵的快速转置算法，说明引入 num[]/cpot[] 的作用。",
  "a":"void FastTranspose(TSMatrix M, TSMatrix &T){\n    T.mu=M.nu; T.nu=M.mu; T.tu=M.tu;\n    if(!T.tu) return;\n    for(int col=1;col<=M.nu;col++) num[col]=0;\n    for(int p=1;p<=M.tu;p++) num[M.data[p].j]++;\n    cpot[1]=1;\n    for(int col=2;col<=M.nu;col++) cpot[col]=cpot[col-1]+num[col-1];\n    for(int p=1;p<=M.tu;p++){\n        int col=M.data[p].j, q=cpot[col]++;\n        T.data[q].i=M.data[p].j;\n        T.data[q].j=M.data[p].i;\n        T.data[q].e=M.data[p].e;\n    }\n}",
  "tip":"num[col]=第 col 列非零元个数；cpot=该列第一个非零元在转置结果中的位置。O(nu+tu)。"},
 {"t":"循环队列：判满判空 ＋ 入队出队","k":"栈与队列","star":2,
  "q":"循环队列 SqQueue{base[], front, rear}，写出判空、判满、入队、出队（牺牲一个单元法）。",
  "a":"bool Empty(SqQueue Q){ return Q.front==Q.rear; }\nbool Full(SqQueue Q){ return (Q.rear+1)%MAXQSIZE==Q.front; }\nbool EnQueue(SqQueue &Q, int e){\n    if(Full(Q)) return false;\n    Q.base[Q.rear]=e; Q.rear=(Q.rear+1)%MAXQSIZE; return true;\n}\nbool DeQueue(SqQueue &Q, int &e){\n    if(Empty(Q)) return false;\n    e=Q.base[Q.front]; Q.front=(Q.front+1)%MAXQSIZE; return true;\n}",
  "tip":"判满两种方法：牺牲一单元 (rear+1)%M==front，或设 size 字段。手算题常给 front/rear 让你算元素个数 (rear-front+M)%M。"},
 {"t":"图：邻接表 DFS 递归 ＋ BFS 队列","k":"图","star":2,
  "q":"对邻接表存储的图，写出从 v 出发的深度优先（递归）和广度优先（借助队列）遍历算法。",
  "a":"bool visited[MAX_V];\nvoid DFS(ALGraph G, int v){\n    visited[v]=true; visit(v);\n    for(ArcNode *p=G.vertices[v].first; p; p=p->nextarc)\n        if(!visited[p->adjvex]) DFS(G,p->adjvex);\n}\nvoid BFS(ALGraph G, int v){\n    InitQueue(Q); visited[v]=true; visit(v); EnQueue(Q,v);\n    while(!QueueEmpty(Q)){\n        DeQueue(Q,u);\n        for(ArcNode *p=G.vertices[u].first; p; p=p->nextarc)\n            if(!visited[p->adjvex]){visited[p->adjvex]=true; visit(p->adjvex); EnQueue(Q,p->adjvex);}\n    }\n}",
  "tip":"2026 春卷考了给图手写 DFS/BFS 序列：按邻接点编号从小到大。BFS 一定要『访问即标记即入队』，防止重复入队。"},
 {"t":"中缀表达式转后缀（栈的应用）","k":"栈与队列","star":2,
  "q":"借助运算符栈，手算将 A+B*C-(D-E)# 转为后缀表达式，给出每步栈与输出变化。",
  "a":"规则：操作数直接输出；'(' 入栈；')' 弹栈输出至 '('；运算符与栈顶比较，栈顶优先级>=当前则弹栈输出，当前符入栈；# 弹空全栈。\nA+B*C-(D-E)# => ABC*+DE--\n步骤要点：* 先于 + 输出；-( 时 D-E 先输出，再弹 -。",
  "tip":"手算表格三列：当前符号 / 运算符栈 / 输出串。考试最常见坑：'-' 与栈顶同优先级要先弹再入。"},
]

# ---------------- 理论问答（题库 bank.json 数据结构 135 题） ----------------
TYPE_NAME = {"single": "单选", "tf": "判断", "fill": "填空", "solve": "解答"}
bank = json.load(open(os.path.join(ROOT, "src", "stem-quiz", "data", "bank.json"), encoding="utf-8"))
quiz = []
for q in bank:
    if q.get("sub") != "数据结构":
        continue
    quiz.append({
        "id": "q%s_%s_%d" % (q["paper"], q["sec"], q["n"]),
        "paper": q["paper"], "tn": TYPE_NAME[q["type"]],
        "q": q["q"],
        "o": q.get("o"),
        "a": q["a"],
        "e": (q.get("e") or "").strip(),
        "topic": q.get("topic", ""),
    })

# ---------------- 生成 HTML ----------------
def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def js(s): return json.dumps(s, ensure_ascii=False)

GROUPS = [("list","顺序表与文件"),("search","查找"),("sort","排序"),("graph","规则与图")]

# 判题数据（build_judge_data.py 生成；未生成则为空 -> 页面编辑器退化为模板对照模式）
JUDGE_PATH = os.path.join(ROOT, "src", "codesign-judge", "judge.js")
judge = {}
if os.path.exists(JUDGE_PATH):
    m = re.search(r'window\.JUDGE\s*=\s*(.*);', open(JUDGE_PATH, encoding="utf-8").read(), re.S)
    if m:
        judge = json.loads(m.group(1))

# 在骨架里把 TODO 占位替换成醒目的【填空 N】标记，并记录本题要填哪些函数
BLANK_RE = re.compile(r'/\*\s*TODO[:：][^*]*\*/')
from collections import Counter
for p in problems:
    skobj = judge.get(p["pid"])
    if not skobj or not skobj.get("skeleton"):
        p["blanks"] = []
        continue
    sk = skobj["skeleton"]
    names = []
    def _blank_repl(m, _sk=sk, _names=names):
        pre = _sk[:m.start()]
        mm = re.findall(r'([A-Za-z_]\w*)\s*\([^;{}]*\)\s*\{[ \t]*$', pre)
        nm = mm[-1] if mm else "待填函数"
        _names.append(nm)
        return "\n    // ==================== 【填空 %d】%s：请在这里写实现（写完删掉本行提示） ====================\n    " % (len(_names), nm)
    new_sk = BLANK_RE.sub(_blank_repl, sk)
    cnt = Counter(names)
    seen = {}
    labels = []
    for nm in names:
        seen[nm] = seen.get(nm, 0) + 1
        labels.append(nm if cnt[nm] == 1 else "%s (%d)" % (nm, seen[nm]))
    skobj["skeleton"] = new_sk
    p["blanks"] = labels

data = {"problems": problems, "handwritten": HANDWRITTEN, "groups": [list(g) for g in GROUPS],
        "quiz": quiz, "judge": judge}

# ---- 舞动公开题库：课设 18 题 / 手写 14 题的相似题映射（只嵌 id+标题，题面按需加载）----
WD_DIR = os.path.join(ROOT, "src", "wudong-bank")
wd_titles = {}
try:
    for _t in json.load(open(os.path.join(WD_DIR, "topics.json"), encoding="utf-8")):
        wd_titles[_t["id"]] = _t["title"]
except Exception:
    pass
wdrel = {"code": {}, "hw": []}
try:
    _r = json.load(open(os.path.join(WD_DIR, "related.json"), encoding="utf-8"))
    for _pid, _ids in (_r.get("design") or {}).items():
        wdrel["code"][_pid] = [[i, wd_titles[i]] for i in _ids if i in wd_titles]
    wdrel["hw"] = [[[i, wd_titles[i]] for i in _ids if i in wd_titles] for _ids in (_r.get("hw") or [])]
    wdrel["learn"] = _r.get("learn") or {"code": {}, "hw": [], "quiz": {}}
except Exception:
    pass
data["wdrel"] = wdrel
for _q in quiz:
    _q["la"] = int((wdrel.get("learn") or {}).get("quiz", {}).get(_q["id"]) or 0)
WD_N = len(wd_titles)

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>数据结构刷题 · 课设代码 + 选择问答</title>
<style>
:root{--ink:#111;--mid:#666;--line:#ddd;--bg:#fff;--soft:#f6f6f6}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink);background:var(--bg);line-height:1.6}
.wrap{max-width:960px;margin:0 auto;padding:24px 18px 80px}
header{border-bottom:2px solid var(--ink);padding:14px 0 12px;margin-bottom:6px}
.brand{font-family:ui-monospace,Consolas,monospace;letter-spacing:.1em;font-weight:700;font-size:18px;text-decoration:none;color:var(--ink);display:inline-block;min-height:32px;padding:4px 0}
.brand span{color:var(--mid);font-weight:400;margin-left:.5em;font-size:13px}
.top-links{float:right;font-family:ui-monospace,Consolas,monospace;font-size:11px}
.top-links a{color:var(--mid);text-decoration:none;margin-left:14px;display:inline-block;min-height:32px;padding:8px 0;line-height:1.2}
.top-links a:hover{color:var(--ink)}
h1{font-size:22px;margin:18px 0 4px}
.sub{color:var(--mid);font-size:13px;margin-bottom:14px}
.tabs{display:flex;border-bottom:1px solid var(--line);margin:18px 0}
.tabs button{flex:1;padding:12px 6px;border:none;background:none;font-size:14px;cursor:pointer;color:var(--mid);border-bottom:2px solid transparent;font-family:inherit}
.tabs button.on{color:var(--ink);border-bottom-color:var(--ink);font-weight:600}
.prog{font-family:ui-monospace,Consolas,monospace;font-size:12px;color:var(--mid);margin:8px 0 0}
.prog b{color:var(--ink)}
.group-h{font-family:ui-monospace,Consolas,monospace;font-size:12px;letter-spacing:.15em;color:var(--mid);margin:26px 0 8px;border-bottom:1px solid var(--line);padding-bottom:6px}
.item{border:1px solid var(--line);margin:10px 0;background:var(--bg)}
.item-head{display:flex;align-items:center;gap:10px;padding:12px 14px;cursor:pointer;user-select:none}
.item-head:hover{background:var(--soft)}
.no{font-family:ui-monospace,Consolas,monospace;font-size:12px;color:var(--mid);min-width:26px}
.it-title{flex:1;font-size:15px;font-weight:600}
.done-tag{font-size:11px;font-family:ui-monospace,Consolas,monospace;color:var(--mid);border:1px solid var(--line);padding:2px 8px;display:none}
.item.done .done-tag{display:inline}
.arrow{color:var(--mid);font-size:12px}
.item-body{display:none;border-top:1px solid var(--line);padding:16px 14px}
.item.open .item-body{display:block}
.hint{font-size:13px;color:var(--mid);margin:8px 0 12px;padding-left:10px;border-left:3px solid var(--ink)}
.desc{background:var(--soft);padding:12px 14px;font-size:13.5px;white-space:pre-wrap;margin:10px 0;overflow-x:auto}
.fn{margin:16px 0}
.fn-name{font-family:ui-monospace,Consolas,monospace;font-size:13px;font-weight:700;letter-spacing:.05em}
pre{background:#fff;color:var(--ink);border:1px solid var(--line);padding:12px 14px;font-size:12.5px;line-height:1.55;overflow-x:auto;font-family:ui-monospace,Consolas,monospace;white-space:pre}
.btn{display:inline-block;border:1px solid var(--ink);background:var(--bg);color:var(--ink);font-size:12px;padding:7px 14px;cursor:pointer;font-family:ui-monospace,Consolas,monospace;letter-spacing:.08em;margin:4px 6px 4px 0;min-height:32px}
.btn:hover{background:var(--ink);color:#fff}
.btn.ghost{border-color:var(--line);color:var(--mid)}
.qsync{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:4px 0 10px;padding:8px 10px;border:1px solid var(--line);background:#fff;font-size:12px;color:var(--mid);line-height:1.6}
.qsync input{border:1px solid var(--line);background:#fff;color:#111;padding:6px 8px;font-size:12px;min-height:30px;width:118px;max-width:38vw;font-family:inherit}
.qsync input:focus{outline:2px solid var(--ink);outline-offset:-1px}
.qsync .btn{margin:0}
.qsync b{color:var(--ink)}
@media(max-width:480px){.qsync input{max-width:44vw}.qsync{gap:4px}}
.mark{margin-top:12px;font-size:13px}
.mark label{cursor:pointer;user-select:none;color:var(--mid)}
.item.done .mark label{color:var(--ink)}
.tip{font-size:13px;color:var(--mid);border-left:3px solid var(--line);padding-left:10px;margin-top:10px}
.stars{color:var(--ink);font-size:12px;letter-spacing:2px}
/* ---- 左右布局：题面 / 编辑器 ---- */
.work{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.work-l{min-width:0}
.work-r{min-width:0;display:flex;flex-direction:column}
.edbar{display:flex;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap}
.btn.run{background:var(--ink);color:#fff;border-color:var(--ink)}
.btn.run:hover{background:#333}
.btn.run:disabled{opacity:.5;cursor:wait}
.edtip{font-size:11.5px;color:var(--mid);font-family:ui-monospace,Consolas,monospace}
textarea.code{width:100%;min-height:320px;resize:vertical;background:#fff;color:#111;border:1px solid var(--ink);padding:12px 14px;font-family:ui-monospace,Consolas,monospace;font-size:12.5px;line-height:1.55;white-space:pre;tab-size:4;border-radius:2px}
textarea.code:focus{outline:2px solid var(--ink)}
.jres{margin-top:10px}
.jmsg{font-size:13px;color:var(--mid);padding:8px 0}
.jmsg.err{color:#a11}
.tc{border:1px solid var(--line);padding:9px 12px;margin:8px 0;font-size:13px}
.tc.ok{border-color:#161;background:#f4faf4}
.tc.bad{border-color:#a11;background:#fdf5f5}
.tc .tcin{display:block;font-size:12px;color:var(--mid);margin:4px 0;font-family:ui-monospace,Consolas,monospace;white-space:pre-wrap}
.tc .tcdiff{display:block;font-size:12.5px;color:#a11;margin:4px 0}
.jres pre{margin:6px 0;max-height:260px}
.warn{background:var(--soft);border:1px solid var(--line);padding:10px 14px;font-size:13px;color:var(--mid);margin:14px 0}
/* ---- 问答刷题 ---- */
.qfilters{display:flex;flex-wrap:wrap;gap:6px;margin:14px 0 6px}
.chip{border:1px solid var(--line);background:var(--bg);color:var(--mid);font-size:12px;padding:6px 12px;cursor:pointer;font-family:ui-monospace,Consolas,monospace;min-height:30px}
.chip.on{border-color:var(--ink);color:var(--ink);font-weight:600}
.chip.warn-c.on{border-color:#a11;color:#a11}
.qcard{border:1px solid var(--ink);padding:18px 16px;margin:12px 0}
.qmeta{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;color:var(--mid);margin-bottom:10px;display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.badge{border:1px solid var(--line);padding:1px 8px}
.badge.bad{border-color:#a11;color:#a11}
.badge.ok{border-color:#161;color:#161}
.qtext{font-size:15px;white-space:pre-wrap;margin:6px 0 14px}
.opt{display:block;width:100%;text-align:left;border:1px solid var(--line);background:var(--bg);font-size:14px;padding:11px 13px;margin:7px 0;cursor:pointer;font-family:inherit;line-height:1.5;min-height:42px}
.opt:hover:not(:disabled){border-color:var(--ink)}
.opt:disabled{cursor:default;color:var(--mid)}
.opt.right{border-color:#161;background:#f2f8f2;color:#161;font-weight:600}
.opt.wrong{border-color:#a11;background:#fbf2f2;color:#a11}
.qans{background:var(--soft);border-left:3px solid var(--ink);padding:12px 14px;font-size:13.5px;white-space:pre-wrap;margin:12px 0}
.qexp{font-size:13px;color:var(--mid);margin:10px 0}
.qbtns{margin-top:12px}
.qfoot{font-family:ui-monospace,Consolas,monospace;font-size:12px;color:var(--mid);margin:14px 0;display:flex;flex-wrap:wrap;gap:10px}
.qfoot b{color:var(--ink)}
.qdone{text-align:center;padding:26px 10px}
.qdone .big{font-size:17px;font-weight:700;margin-bottom:8px}
.actionbar{position:sticky;top:0;z-index:30;background:var(--bg);display:flex;gap:8px;flex-wrap:wrap;padding:10px 0;margin:12px 0 4px;border-bottom:1px solid var(--line)}
.actionbar .go{flex:1 1 180px;border:1px solid var(--ink);background:var(--ink);color:#fff;font-size:14px;font-weight:700;padding:11px 12px;cursor:pointer;font-family:inherit;text-align:center}
.actionbar .go:hover{background:#333}
.blanks{border:2px solid #b36b00;background:#fff8e6;padding:10px 12px;margin:10px 0}
.blanks-t{font-size:12.5px;font-weight:700;color:#8a4b00;margin-bottom:6px}
.blanks-l{display:flex;flex-wrap:wrap;gap:6px}
.blank-chip{display:inline-block;border:2px solid #b36b00;background:#ffe2a8;color:#5a3200;font-family:ui-monospace,Consolas,monospace;font-size:12.5px;font-weight:700;padding:3px 9px}
.blankmark{background:#ffe2a8;border-bottom:2px solid #b36b00;padding:0 3px;font-weight:700}
.practice-head{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;border:1px solid var(--ink);padding:12px 14px;margin:14px 0 8px;background:var(--soft)}
.practice-head b{font-size:15px}
.pmeta{font-family:ui-monospace,Consolas,monospace;font-size:12px;color:var(--mid);margin-left:10px}
.recline{border-left:4px solid #b36b00;background:#fff8e6;padding:9px 12px;font-size:13px;margin:8px 0}
.reccard{border:1px solid var(--line);background:var(--soft);padding:12px 14px;margin:12px 0;font-size:13.5px}
.recnext{margin:8px 0;font-size:13.5px}
.rec-label{display:inline-block;background:var(--ink);color:#fff;font-size:11px;padding:1px 7px;margin-right:6px}
.rectitle{font-weight:700}
.recreason{color:var(--mid);font-size:12.5px;margin-left:6px}
/* ---- 公开题库 + 相似题推荐 ---- */
.tabs{flex-wrap:wrap}
.bdg{font-family:ui-monospace,Consolas,monospace;font-size:11px;color:var(--mid);border:1px solid var(--line);padding:1px 6px;white-space:nowrap}
.bhead{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:10px 0 4px}
.bhead input{border:1px solid var(--line);padding:7px 10px;font-size:13px;min-height:32px;min-width:140px;flex:1;font-family:inherit;background:#fff;color:#111}
.bhead input:focus{outline:2px solid var(--ink);outline-offset:-1px}
.simbox{border:1px dashed #b36b00;background:#fffdf5;padding:9px 11px;margin:10px 0;font-size:12.5px}
.simbox .st{font-weight:700;color:#8a4b00;margin-bottom:6px;font-size:12.5px}
.simchip{display:inline-block;border:1px solid #b36b00;color:#5a3200;background:#fff;font-size:12px;padding:5px 9px;margin:3px 5px 3px 0;cursor:pointer;font-family:inherit;min-height:30px;text-align:left}
.simchip:hover{background:#ffe2a8}
.sec{margin:8px 0;font-size:13px}
.sec-t{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;color:var(--mid);letter-spacing:.08em;margin-bottom:2px}
.sec pre{margin:0;font-size:12.5px}
.modal{display:none;position:fixed;left:0;top:0;right:0;bottom:0;background:rgba(0,0,0,.45);z-index:100;padding:16px;overflow:auto}
.modal.on{display:block}
.modal-body{max-width:680px;margin:24px auto;background:#fff;border:1px solid var(--ink);padding:18px 16px 16px;position:relative}
.modal-x{position:absolute;right:6px;top:6px;border:none;background:none;font-size:20px;cursor:pointer;color:var(--mid);min-width:32px;min-height:32px}
.learnbtn{display:inline-block;border:1px dashed #1f4e8c;background:#f4f8ff;color:#1f4e8c;font-size:12.5px;padding:6px 11px;margin:4px 0 8px;cursor:pointer;font-family:inherit;min-height:32px;letter-spacing:.02em}
.learnbtn:hover{background:#1f4e8c;color:#fff}
.lname{font-size:18px;font-weight:700;margin:8px 0 10px;padding-right:28px}
.lsec{border-top:1px solid var(--line);padding:10px 0 4px;margin-top:6px}
.lsec-t{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;letter-spacing:.1em;color:var(--mid);margin-bottom:6px}
.lh{font-weight:700;font-size:14px;margin:10px 0 4px}
.lp{font-size:13.5px;line-height:1.85;margin:4px 0 8px;word-break:break-word}
.lcode{background:var(--soft);border:1px solid var(--line);padding:10px 12px;font-size:12px;line-height:1.55;overflow:auto;max-height:340px;white-space:pre;font-family:Consolas,"Courier New",monospace;margin:6px 0 8px}
.limg{margin:8px 0;text-align:center}
.limg img{max-width:100%;height:auto;border:1px solid var(--line);background:#fff}
.lfoot{margin-top:14px;padding-top:10px;border-top:1px solid var(--line);display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.lfoot a{font-size:12px;color:var(--mid)}
@media(max-width:640px){
 .tabs button{flex:1 1 44%}
 .actionbar{position:static}
 .actionbar .go{flex:1 1 100%}
 .wrap{padding:16px 12px 60px}
 .top-links{float:none;margin:8px 0 0}
 .top-links a{margin:0 6px 0 0;padding:8px 12px}
 h1{font-size:20px}
 .item-head{padding:11px 10px}
 .it-title{font-size:14px}
 .item-body{padding:13px 10px}
 pre{font-size:12px}
 .tabs button{padding:11px 4px;font-size:13px}
 .qcard{padding:14px 11px}
 .qtext{font-size:14px}
 .opt{padding:10px 11px;font-size:13.5px}
 .chip{padding:6px 10px}
 .work{grid-template-columns:1fr}
 textarea.code{min-height:240px;font-size:12px}
}
</style>
</head>
<body>
<div class="wrap">
<header>
  <a class="brand" href="../index.html">BFU EXAM REVIEW<span>期末复习</span></a>
  <div class="top-links"><a href="../index.html">首页</a><a href="../quiz/stem.html">题库</a><a href="../map.html">图谱</a></div>
</header>
<h1>数据结构刷题 · 课设代码 ＋ 选择问答</h1>
<div class="sub">课设 18 题模板（原提交 80/80）· 期末手写代码冲刺 · 五套模拟卷 135 道选择/判断/填空/解答 · 老师确认考「代码填空和问答」</div>
<div class="warn">四种刷法：① 课设/手写题先自己写再对答案；② 问答刷题即点即判，答错自动进错题本；③ 错题重练只刷错题，<b>连对 2 次自动消灭</b>，直到全部会为止；④ 公开题库（舞动 285 题，含官方测试用例，可直接在线判题），每题都带<b>相似题推荐</b>，不会做随时点「<b>我不会这个知识点，马上学</b>」看步骤 / 分析 / 代码 / 流程图。进度先存本机；登录账号（密码）后跨设备同步错题本、已掌握和代码草稿。</div>
<div class="prog">进度：<b id="stat"></b></div>
<div class="actionbar">
  <button class="go" onclick="startPractice('code')">▶ 一键刷题 · 课设代码</button>
  <button class="go" onclick="startPractice('hw')">▶ 一键刷题 · 手写代码</button>
  <button class="go" onclick="startPractice('quiz')">▶ 一键刷题 · 问答刷题</button>
  <button class="go" onclick="startPractice('bank')">▶ 一键刷题 · 公开题库</button>
</div>
<div class="tabs" id="tabs">
  <button id="tab-p" class="on" onclick="tab('p')">课设代码 18 题</button>
  <button id="tab-w" onclick="tab('w')">手写代码冲刺</button>
  <button id="tab-q" onclick="tab('q')">问答刷题 135 题</button>
  <button id="tab-b" onclick="tab('b')">公开题库 """ + str(WD_N) + """ 题</button>
</div>
<div id="list-p"></div>
<div id="list-w" style="display:none"></div>
<div id="quiz" style="display:none"></div>
<div id="list-b" style="display:none"></div>
<div id="practice" style="display:none"></div>
</div>
<div id="modal" class="modal" onclick="if(event.target===this)closeModal()"><div id="modal-body" class="modal-body"></div></div>
<script>
var DATA = """ + js(data) + """;
var KEY = "bfu_codesign_v1";
var CK = "bfu_codesign_code_v1";
var WKEY = "bfu_codesign_wrong_v1";
var CWKEY = "bfu_codesign_codewrong_v1", HWKEY = "bfu_codesign_hwwrong_v1";
var UIDKEY = "bfu_wb_uid", TKEY = "bfu_wb_token", NKEY = "bfu_wb_name";
var uid = "", token = "", uname = "";
try { uid = localStorage.getItem(UIDKEY) || ""; token = localStorage.getItem(TKEY) || ""; uname = localStorage.getItem(NKEY) || ""; } catch(e){}
function skey(base){ return uid ? base + "::" + uid : base; }
function loadObj(base){
  try { var v = JSON.parse(localStorage.getItem(skey(base)) || "{}"); return (v && typeof v === "object") ? v : {}; } catch(e){ return {}; }
}
/* 条目级时间戳（LWW 同步）：saveObj 自动为发生变化的 key 打时间戳；被删掉的 key 保留旧时间戳作墓碑 */
function tsKey(base){ return base + "_ts"; }
function loadTs(base){
  try { var v = JSON.parse(localStorage.getItem(skey(tsKey(base))) || "{}"); return (v && typeof v === "object") ? v : {}; } catch(e){ return {}; }
}
function saveTs(base, ts){ try { localStorage.setItem(skey(tsKey(base)), JSON.stringify(ts)); } catch(e){} }
function saveObj(base, obj){
  var nk = skey(base), nv;
  try { nv = JSON.stringify(obj); } catch(e){ return; }
  var ov = null;
  try { ov = localStorage.getItem(nk); } catch(e){}
  if(ov === nv) return;
  var old = {};
  if(ov){ try { old = JSON.parse(ov) || {}; } catch(e){} }
  var ts = loadTs(base), now = Date.now(), hit = false, keys = {};
  Object.keys(obj || {}).forEach(function(k){ keys[k] = 1; });
  Object.keys(old || {}).forEach(function(k){ keys[k] = 1; });
  Object.keys(keys).forEach(function(k){
    if(JSON.stringify(old[k]) !== JSON.stringify(obj[k])){ ts[k] = now; hit = true; }
  });
  if(hit) saveTs(base, ts);
  try { localStorage.setItem(nk, nv); } catch(e){}
}
var done = loadObj(KEY);
var codes = loadObj(CK);
var MODE = "", CUR_CODE = null, CUR_HW = -1, CUR_BANK = -1;
/* ===== 舞动公开题库（285 题）：按需加载 quiz/wudong-bank.js ===== */
var WD = null, BMAP = {}, BCAT = "全部", BKW = "";
var BANK_TPL = "#include <bits/stdc++.h>\\nusing namespace std;\\n\\nint main() {\\n    \\n    return 0;\\n}\\n";
function ensureBank(cb){
  if(window.WD_BANK){ WD = window.WD_BANK; if(!BMAP.__init){ WD.list.forEach(function(t){ BMAP[t.id] = t; }); BMAP.__init = 1; } cb(); return; }
  if(window.__wdLoading){ window.__wdCbs.push(cb); return; }
  window.__wdLoading = 1; window.__wdCbs = [cb];
  var s = document.createElement("script"); s.src = "wudong-bank.js";
  s.onload = function(){
    WD = window.WD_BANK; WD.list.forEach(function(t){ BMAP[t.id] = t; }); BMAP.__init = 1;
    window.__wdLoading = 0; var cbs = window.__wdCbs || []; window.__wdCbs = [];
    cbs.forEach(function(f){ try{ f(); }catch(e){} });
  };
  s.onerror = function(){
    window.__wdLoading = 0;
    var el = document.getElementById("list-b");
    if(el){ el.style.display = ""; el.innerHTML = '<div class="warn">公开题库数据加载失败，请检查网络后刷新重试。</div>'; }
  };
  document.head.appendChild(s);
}
function bankDoneN(){ var n = 0; if(WD) WD.list.forEach(function(t){ if(done["b" + t.id]) n++; }); return n; }
function bankWrongKeys(){ return Object.keys(codeWrong).filter(function(k){ return k.charAt(0) === "w" && codeWrong[k] && codeWrong[k].w > 0; }); }
function simChipsInner(ids, skipId){
  var h = "";
  (ids || []).forEach(function(id){
    if(skipId && Number(id) === Number(skipId)) return;
    var t = BMAP[id]; if(!t) return;
    h += '<button class="simchip" onclick="simChipClick(' + id + ')">' + esc(t.title) + ' <span style="color:var(--mid)">· ' + esc(t.cat) + '</span></button>';
  });
  return h;
}
function simChipClick(id){
  if(MODE === "bank"){ if(!BMAP[id]) return; renderBankPractice({t: BMAP[id], reason: "相似题推荐：与刚做过的题同考点"}); window.scrollTo(0, 0); return; }
  openBankTopic(id);
}
function openBankTopic(id){
  tab("b");
  ensureBank(function(){
    var el = document.getElementById("bt" + id);
    if(!el){
      BCAT = "全部"; BKW = ""; var kw = document.getElementById("bkw"); if(kw) kw.value = "";
      renderBList(); el = document.getElementById("bt" + id);
    }
    if(el){ el.classList.add("open"); if(el.scrollIntoView) el.scrollIntoView({block: "start"}); }
  });
}
function simRelCode(pid){
  var arr = (DATA.wdrel && DATA.wdrel.code) ? DATA.wdrel.code[pid] : null;
  if(!arr || !arr.length) return "";
  var h = "";
  arr.forEach(function(x){ h += '<button class="simchip" onclick="openBankTopic(' + x[0] + ')">' + esc(x[1]) + '</button>'; });
  return '<div class="simbox"><div class="st">相似题推荐（舞动公开题库，同考点，点一下直接去做，可在线判题）</div>' + h + '</div>';
}
function simRelHw(i){
  var arr = (DATA.wdrel && DATA.wdrel.hw) ? DATA.wdrel.hw[i] : null;
  if(!arr || !arr.length) return "";
  var h = "";
  arr.forEach(function(x){ h += '<button class="simchip" onclick="openBankTopic(' + x[0] + ')">' + esc(x[1]) + '</button>'; });
  return '<div class="simbox"><div class="st">相似题巩固（舞动公开题库）</div>' + h + '</div>';
}

/* ===== 知识点讲解：我不会这个知识点，马上学（按需加载 quiz/wudong-learn.js） ===== */
var LEARN = null, LMAP = {}, __learnLoading = 0, __learnCbs = [];
function ensureLearn(cb){
  if(LEARN){ cb(); return; }
  if(__learnLoading){ __learnCbs.push(cb); return; }
  __learnLoading = 1; __learnCbs = [cb];
  var s = document.createElement("script"); s.src = "wudong-learn.js";
  s.onload = function(){
    LEARN = window.WD_LEARN || {list: []}; LMAP = {};
    (LEARN.list || []).forEach(function(x){ LMAP[x.id] = x; });
    __learnLoading = 0; var cbs = __learnCbs || []; __learnCbs = [];
    cbs.forEach(function(f){ try{ f(); }catch(e){} });
  };
  s.onerror = function(){
    __learnLoading = 0; __learnCbs = [];
    alert("知识点讲解加载失败，请检查网络后重试");
  };
  document.head.appendChild(s);
}
function learnBtn(aid){
  if(!aid) return "";
  return '<div class="learnrow"><button class="learnbtn" onclick="openLearn(' + aid + ')">我不会这个知识点，马上学 →</button></div>';
}
function learnEsc(s){ return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function learnInline(s){
  s = String(s || "").replace(/&emsp;/g, "\\u3000\\u3000").replace(/&nbsp;/g, " ");
  s = learnEsc(s);
  s = s.replace(/\\*\\*([^*]+)\\*\\*/g, "<b>$1</b>");
  return s;
}
/* 把舞动返回的讲解文本（#### 标题 / ``` 代码块 / &emsp; 段落）渲染成 HTML */
function learnMdBlocks(txt){
  var chunks = String(txt || "").replace(/\\r\\n/g, "\\n").split("```");
  var h = "";
  chunks.forEach(function(ch, idx){
    if(idx % 2 === 1){
      var code = ch.replace(/^[A-Za-z0-9_+#\\-]*\\s*\\n/, "").replace(/\\s+$/, "");
      h += '<pre class="lcode">' + learnEsc(code) + '</pre>';
      return;
    }
    var lines = ch.split("\\n"), buf = [];
    function flush(){
      if(!buf.length) return;
      h += '<div class="lp">' + learnInline(buf.join("\\n")).replace(/\\n/g, "<br>") + '</div>';
      buf = [];
    }
    lines.forEach(function(ln){
      var t = ln.trim();
      if(!t){ flush(); return; }
      var hm = t.match(/^#{2,6}\\s*(.+)$/);
      if(hm){ flush(); h += '<div class="lh">' + learnEsc(hm[1]) + '</div>'; return; }
      var im = t.match(/^!\\[[^\\]]*\\]\\(([^)]+)\\)$/);
      if(im){ flush(); return; }
      if(/^[-*]\\s+/.test(t)){ buf.push("· " + t.replace(/^[-*]\\s+/, "")); return; }
      buf.push(t);
    });
    flush();
  });
  return h;
}
function openLearn(aid){
  ensureLearn(function(){
    var L = LMAP[aid];
    if(!L) return;
    var h = '<button class="modal-x" onclick="closeModal()">×</button>'
      + '<div class="qmeta"><span class="badge">知识点 · 马上学</span>' + (L.cat ? '<span class="badge">' + learnEsc(L.cat) + '</span>' : '') + '</div>'
      + '<div class="lname">' + learnEsc(L.name) + '</div>';
    if(L.desc) h += '<div class="lsec"><div class="lsec-t">题目 / 算法描述</div>' + learnMdBlocks(L.desc) + '</div>';
    if(L.steps) h += '<div class="lsec"><div class="lsec-t">算法步骤</div>' + learnMdBlocks(L.steps) + '</div>';
    if(L.ana) h += '<div class="lsec"><div class="lsec-t">算法分析（时间 / 空间复杂度）</div>' + learnMdBlocks(L.ana) + '</div>';
    if(L.sample && L.sample.indexOf("```") >= 0){
      h += '<div class="lsec"><div class="lsec-t">算法代码（C++）</div>' + learnMdBlocks(L.sample) + '</div>';
    } else if(L.code){
      h += '<div class="lsec"><div class="lsec-t">算法代码（C++）</div><pre class="lcode">' + learnEsc(L.code) + '</pre></div>';
    }
    if(L.imgs && L.imgs.length){
      h += '<div class="lsec"><div class="lsec-t">算法流程图</div>' + L.imgs.map(function(im){
        return '<div class="limg"><img loading="lazy" alt="' + learnEsc(im[0]) + '" src="' + learnEsc(im[1]) + '"></div>';
      }).join("") + '</div>';
    }
    h += '<div class="lfoot"><button class="btn run" onclick="closeModal()">看完了，回去继续刷题</button><a href="https://dancingalgo.cn/" target="_blank" rel="noopener">去舞动看动画演示 ↗</a></div>';
    document.getElementById("modal-body").innerHTML = h;
    var m = document.getElementById("modal"); m.className = "modal on"; m.scrollTop = 0;
  });
}

function esc(s){return s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}
/* ================= 在线编辑器 + 一键测试 ================= */
var JUDGE_API = "https://8.140.52.117:8443";
function taKey(e, pid){
  if(e.key === "Tab"){
    e.preventDefault();
    var t = e.target, s = t.selectionStart;
    t.value = t.value.slice(0,s) + "    " + t.value.slice(t.selectionEnd);
    t.selectionStart = t.selectionEnd = s + 4;
  }
}
function saveCode(pid, ta){
  codes[pid] = ta.value;
  saveObj(CK, codes);
  syncPush();
}
function resetCode(pid){
  var j = DATA.judge[pid];
  codes[pid] = j ? (j.skeleton || "") : BANK_TPL;
  saveObj(CK, codes);
  syncPush();
  var ta = document.getElementById("code_" + pid);
  if(ta) ta.value = codes[pid];
  var jr = document.getElementById("jr_" + pid);
  if(jr) jr.innerHTML = "";
}
function normOut(s){
  var CR = String.fromCharCode(13), LF = String.fromCharCode(10), T = String.fromCharCode(9);
  s = s.split(CR).join("");
  var tail = new RegExp("[" + T + " ]+$");
  return s.split(LF).map(function(x){return x.replace(tail,"")}).join(LF).replace(tail,"");
}
function diffHint(expect, got){
  var LF = String.fromCharCode(10), T = String.fromCharCode(9);
  var e = normOut(expect).split(LF), g = normOut(got).split(LF);
  for(var i = 0; i < Math.max(e.length, g.length); i++){
    if(e[i] !== g[i]) return "第 " + (i+1) + " 行：期望「" + (e[i]||"(空)") + "」实际「" + (g[i]||"(空)") + "」";
  }
  return "";
}
function runJudge(pid, btn){
  var res = document.getElementById("jr_" + pid);
  var isBank = pid.charAt(0) === "w";
  var sk = isBank ? null : DATA.judge[pid];
  if(!isBank && !sk){ res.innerHTML = '<div class="jmsg">该题暂无测试数据</div>'; return; }
  var tries = parseInt(btn.getAttribute("data-tries") || "0", 10);
  btn.disabled = true; btn.textContent = "编译运行中…";
  res.innerHTML = '<div class="jmsg">发送代码到判题服务器…</div>';
  fetch(JUDGE_API + "/api/run", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({pid: pid, code: codes[pid] || ""})
  }).then(function(r){ return r.json().then(function(j){ return {st: r.status, j: j}; }); })
  .then(function(o){
    if(o.st === 503 && o.j && o.j.busy && tries < 2){
      btn.disabled = true; btn.textContent = "排队中…";
      btn.setAttribute("data-tries", String(tries + 1));
      res.innerHTML = '<div class="jmsg">当前判题人数较多，自动排队中，约 ' + (3 * (tries + 1)) + ' 秒后重试（第 ' + (tries + 1) + ' 次）…</div>';
      setTimeout(function(){ runJudge(pid, btn); }, 3000 * (tries + 1));
      return;
    }
    btn.disabled = false; btn.textContent = "▶ 一键测试";
    btn.removeAttribute("data-tries");
    if(o.st !== 200){
      res.innerHTML = '<div class="jmsg err">服务器错误 ' + o.st + ': ' + esc(String(o.j.error || "")) + '</div>';
      return;
    }
    if(o.j.compile_err){
      res.innerHTML = '<div class="jmsg err">✗ 编译失败</div><pre>' + esc(o.j.compile_err) + '</pre>';
      return;
    }
    var pass = 0, h = "";
    o.j.outputs.forEach(function(out, i){
      var exp = (o.j.expects && o.j.expects[i]) ? o.j.expects[i] : "";
      var ok = o.j.oks ? !!o.j.oks[i] : (normOut(out) === normOut(exp));
      var inp = (o.j.params && o.j.params[i] != null) ? o.j.params[i] : "";
      if(ok) pass++;
      h += '<div class="tc ' + (ok ? "ok" : "bad") + '"><b>用例 ' + (i+1) + ' ' + (ok ? "✓ 通过" : "✗ 不通过") + '</b>'
        + '<span class="tcin">参数: ' + esc(inp || "(无)") + '</span>'
        + (ok ? "" : '<span class="tcdiff">' + esc(diffHint(exp, out) || "输出不一致") + '</span>')
        + (ok ? "" : ('<pre>实际输出:' + String.fromCharCode(10) + esc(out) + '</pre>'))
        + '</div>';
    });
    h = '<div class="jmsg ' + (pass === o.j.outputs.length ? "" : "err") + '">结果：' + pass + " / " + o.j.outputs.length + " 用例通过</div>" + h;
    res.innerHTML = h;
    onJudgeDone(pid, pass === o.j.outputs.length);
  })
  .catch(function(e){
    btn.disabled = false; btn.textContent = "▶ 一键测试";
    res.innerHTML = '<div class="jmsg err">判题服务器连不上：' + esc(String(e)) + '<br>可以直接本地 IDE 写完再对照参考答案。</div>';
  });
}
function tab(w){
  document.getElementById("tab-p").className = w==="p"?"on":"";
  document.getElementById("tab-w").className = w==="w"?"on":"";
  document.getElementById("tab-q").className = w==="q"?"on":"";
  document.getElementById("tab-b").className = w==="b"?"on":"";
  document.getElementById("tabs").style.display = "";
  var pr = document.getElementById("practice");
  if(pr && w !== "practice"){ pr.style.display = "none"; }
  document.getElementById("list-p").style.display = w==="p"?"":"none";
  document.getElementById("list-w").style.display = w==="w"?"":"none";
  document.getElementById("quiz").style.display = w==="q"?"":"none";
  var lb = document.getElementById("list-b");
  if(lb) lb.style.display = w==="b"?"":"none";
  if(!(w === "q" && MODE === "quiz")) MODE = "";
  if(w === "b") buildB();
}
/* ===== 公开题库列表 ===== */
function buildB(){
  ensureBank(function(){
    var el = document.getElementById("list-b"); if(!el || el.getAttribute("data-built") === "1") { if(el) updateBankStat(); return; }
    el.setAttribute("data-built", "1");
    el.innerHTML = bankShell();
    renderBList();
  });
}
function bChipsHTML(){
  var chips = '<button class="chip' + (BCAT === "全部" ? " on" : "") + '" onclick="setBCat(\\'全部\\')">全部 ' + WD.list.length + '</button>';
  WD.cats.forEach(function(c){
    var n = 0; WD.list.forEach(function(t){ if(t.cat === c) n++; });
    if(n) chips += '<button class="chip' + (BCAT === c ? " on" : "") + '" onclick="setBCat(\\'' + c + '\\')">' + c + ' ' + n + '</button>';
  });
  return chips;
}
function bankShell(){
  return '<div class="warn">舞动公开题库 ' + WD.list.length + ' 题（含官方测试用例，可直接在线写代码判题）。每题都带<b>相似题推荐</b>（按考点 + 题面文本相似度计算）和「<b>我不会这个知识点，马上学</b>」按钮；点标题展开题目 → 右侧写代码 → 「▶ 一键测试」。</div>'
    + '<div class="bhead" id="bstat"></div>'
    + '<div class="qfilters" id="bchips">' + bChipsHTML() + '</div>'
    + '<div class="bhead"><input id="bkw" placeholder="搜标题 / 题面关键词，如：链表 逆置、KMP、哈夫曼" oninput="BKW=this.value.trim();renderBList()"></div>'
    + '<div id="blist"></div>';
}
function setBCat(c){
  BCAT = c;
  var el = document.getElementById("bchips"); if(el) el.innerHTML = bChipsHTML();
  renderBList();
}
function updateBankStat(){
  var st = document.getElementById("bstat");
  if(st && WD) st.innerHTML = '<span style="font-size:12px;color:var(--mid)">' + bankStatText() + '</span>';
}
function bankStatText(){
  if(!WD) return "";
  return "已掌握 " + bankDoneN() + " / " + WD.list.length + " 题 · 错题 " + bankWrongKeys().length + " 题";
}
function renderBList(){
  var el = document.getElementById("blist"); if(!el || !WD) return;
  var list = WD.list.filter(function(t){
    if(BCAT !== "全部" && t.cat !== BCAT) return false;
    if(BKW){
      var s = (t.title + " " + t.kn + " " + t.desc + " " + t.cat).toLowerCase();
      if(s.indexOf(BKW.toLowerCase()) < 0) return false;
    }
    return true;
  });
  var h = "";
  if(!list.length) h = '<div class="warn">没有匹配的题目，换个关键词或分类试试。</div>';
  list.forEach(function(t){ h += bankItemHTML(t, false); });
  el.innerHTML = h;
  saveObj(CK, codes);
  list.forEach(function(t){ var e = document.getElementById("bt" + t.id); if(e && done["b" + t.id]) e.classList.add("done"); });
  var st = document.getElementById("bstat");
  if(st) st.innerHTML = '<span style="font-size:12px;color:var(--mid)">' + bankStatText() + ' · 当前筛选 ' + list.length + ' 题</span>';
}
function bankItemHTML(t, openInPractice){
  var pid = "w" + t.id, key = "bt" + t.id;
  if(!codes[pid]) codes[pid] = BANK_TPL;
  var acc = t.sub ? Math.round(t.acc * 100 / t.sub) : 0;
  var open = openInPractice ? " open" : "";
  return '<div class="item' + open + '" id="' + key + '">'
    + '<div class="item-head" onclick="toggle(\\'' + key + '\\')"><span class="no">' + t.id + '</span><span class="it-title">' + esc(t.title) + '</span>'
    + '<span class="bdg">' + esc(t.cat) + '</span><span class="bdg">' + stars(t.deg + 1) + '</span><span class="bdg">' + (t.sub ? ("通过 " + acc + "%") : "暂无提交") + '</span>'
    + '<span class="done-tag">已掌握</span><span class="arrow">▾</span></div>'
    + '<div class="item-body"><div class="work"><div class="work-l">'
    + (t.kn ? '<div class="hint">知识点：' + esc(t.kn) + '</div>' : '<div class="hint">分类：' + esc(t.cat) + '</div>')
    + learnBtn(t.la)
    + '<div class="desc">' + esc(t.desc) + '</div>'
    + (t.inf ? '<div class="sec"><div class="sec-t">输入格式</div><div style="white-space:pre-wrap;font-size:13px">' + esc(t.inf) + '</div></div>' : '')
    + (t.outf ? '<div class="sec"><div class="sec-t">输出格式</div><div style="white-space:pre-wrap;font-size:13px">' + esc(t.outf) + '</div></div>' : '')
    + (t.ie ? '<div class="sec"><div class="sec-t">样例输入</div><pre>' + esc(t.ie) + '</pre></div>' : '')
    + (t.oe ? '<div class="sec"><div class="sec-t">样例输出</div><pre>' + esc(t.oe) + '</pre></div>' : '')
    + (t.nr && t.nr !== "无" ? '<div class="sec"><div class="sec-t">数据范围</div><div style="font-size:12.5px;color:var(--mid)">' + esc(t.nr) + '</div></div>' : '')
    + '<div class="sec" style="color:var(--mid);font-size:12px">时间限制 ' + esc(t.tl) + ' · 内存限制 ' + esc(t.ml) + ' · <a href="https://dancingalgo.cn/detail/' + t.id + '" target="_blank" rel="noopener" style="color:inherit">在舞动打开原题 ↗</a></div>'
    + '<div class="simbox"><div class="st">相似题推荐（同考点，点一下跳到那题）</div>' + simChipsInner(t.sim, t.id) + '</div>'
    + '</div><div class="work-r">'
    + '<div class="edbar"><button class="btn run" ' + (t.nc ? '' : 'disabled ') + 'onclick="runJudge(\\'' + pid + '\\',this)">▶ 一键测试</button><button class="btn ghost" onclick="resetCode(\\'' + pid + '\\')">重置模板</button><span class="edtip">' + (t.nc ? (t.nc + ' 个官方用例 · 服务器编译判题') : '平台未配置官方用例，暂不可在线判题') + '</span></div>'
    + '<textarea class="code" id="code_' + pid + '" spellcheck="false" onkeydown="taKey(event,\\'' + pid + '\\')" onchange="saveCode(\\'' + pid + '\\',this)">' + esc(codes[pid] || BANK_TPL) + '</textarea>'
    + '<div class="jres" id="jr_' + pid + '"></div>'
    + '</div></div></div></div>';
}
function recommendBank(excludeId){
  if(!WD) return null;
  var ws = bankWrongKeys().filter(function(k){ return k !== "w" + excludeId; });
  ws.sort(function(a, b){ return (codeWrong[b].w || 0) - (codeWrong[a].w || 0); });
  for(var i = 0; i < ws.length; i++){ var t0 = BMAP[parseInt(ws[i].slice(1), 10)]; if(t0) return {t: t0, reason: "错题优先：这题你之前错了 " + codeWrong[ws[i]].w + " 次"}; }
  if(excludeId && BMAP[excludeId]){
    var cur = BMAP[excludeId], sims = cur.sim || [];
    for(var j = 0; j < sims.length; j++){ var s = BMAP[sims[j]]; if(s && !done["b" + s.id]) return {t: s, reason: "相似题巩固：与《" + cur.title + "》同考点（相似度第 " + (j + 1) + "）"}; }
  }
  for(var k = 0; k < WD.list.length; k++){ var t = WD.list[k]; if(!done["b" + t.id] && t.id !== excludeId) return {t: t, reason: "按顺序推进：下一道还没掌握的题"}; }
  var any = WD.list.filter(function(t){ return t.id !== excludeId; })[0];
  return any ? {t: any, reason: "全部已掌握，巩固一题"} : null;
}
function renderBankPractice(rec){
  if(!rec){ document.getElementById("practice").innerHTML = practiceHead("一键刷题 · 公开题库", bankDoneN(), WD ? WD.list.length : 0, bankWrongKeys().length) + '<div class="reccard">没有可推荐的题。</div>'; return; }
  var t = rec.t; CUR_BANK = t.id; CUR_CODE = "w" + t.id;
  document.getElementById("practice").innerHTML =
    practiceHead("一键刷题 · 公开题库", bankDoneN(), WD.list.length, bankWrongKeys().length)
    + '<div class="recline"><b>下一步推荐：</b>《' + esc(t.title) + '》· ' + esc(rec.reason) + '</div>'
    + bankItemHTML(t, true)
    + '<div id="nextbox" class="reccard">在右侧写好代码，点「▶ 一键测试」。全部用例通过会自动标为已掌握，并优先推荐同考点的相似题。</div>';
  var pr = document.getElementById("practice"); if(pr.scrollIntoView) pr.scrollIntoView({block: "start"});
}
function stars(n){var s="";for(var i=0;i<n;i++)s+="★";return s}
function toggle(id){var el=document.getElementById(id);el.classList.toggle("open")}
function reveal(id){var el=document.getElementById(id);el.style.display=el.style.display===""||el.style.display==="none"?"block":"none"}
function mark(key,box){
  if(box.checked) done[key] = true; else delete done[key];
  saveObj(KEY, done);
  syncPush();
  if(MODE){
    var el=document.getElementById(key);
    if(el) el.classList.toggle("done", !!done[key]);
    updateStat();
  } else render();
}
var GROUPNAME={list:"顺序表与文件",search:"查找",sort:"排序",graph:"规则与图"};

function blankBox(p){
  if(!p.blanks || !p.blanks.length) return "";
  return '<div class="blanks"><div class="blanks-t">本题要你填 '+p.blanks.length+' 个空（右侧代码里搜「填空」）：</div><div class="blanks-l">'
    + p.blanks.map(function(b,i){ return '<span class="blank-chip">空'+(i+1)+' · '+esc(b)+'</span>'; }).join("")
    + '</div></div>';
}
function problemHTML(p, openInPractice){
  var key = "p" + p.order;
  var sk = DATA.judge[p.pid];
  if(sk && !codes[p.pid]) codes[p.pid] = sk.skeleton || "";
  var skeleton = (sk && sk.skeleton) || "";
  var fns = p.fns.map(function(f,i){
    return `<div class="fn"><div class="fn-name">${esc(f.name)}</div><button class="btn" onclick="reveal('a${key}_${i}')">参考答案 · ${esc(f.name)}</button><pre id="a${key}_${i}" style="display:none">${esc(f.solution)}</pre></div>`;
  }).join("");
  var editor = sk
    ? `<div class="edbar"><button class="btn run" onclick="runJudge('${p.pid}',this)">▶ 一键测试</button><button class="btn ghost" onclick="resetCode('${p.pid}')">重置模板</button><span class="edtip">${sk.params?sk.params.length:0} 个官方用例 · 服务器编译判题</span></div><textarea class="code" id="code_${p.pid}" spellcheck="false" onkeydown="taKey(event,'${p.pid}')" onchange="saveCode('${p.pid}',this)">${esc(codes[p.pid] || skeleton)}</textarea><div class="jres" id="jr_${p.pid}"></div>`
    : `<div class="jmsg">编辑器数据未生成，可先对照右侧参考答案。</div>`;
  var open = openInPractice ? " open" : "";
  return `<div class="item${open}" id="${key}"><div class="item-head" onclick="toggle('${key}')"><span class="no">${p.order<10?"0":""}${p.order}</span><span class="it-title">${esc(p.title)}</span><span class="done-tag">已掌握</span><span class="arrow">▾</span></div><div class="item-body"><div class="work"><div class="work-l"><div class="hint">考点：${esc(p.hint)}</div>${learnBtn(((DATA.wdrel || {}).learn || {}).code ? DATA.wdrel.learn.code[p.pid] : 0)}${blankBox(p)}${simRelCode(p.pid)}<div class="desc">${esc(p.desc)}</div>${fns}<div class="mark"><label><input type="checkbox" ${done[key]?"checked":""} onchange="mark('${key}',this)"> 已掌握（能独立写出来）</label></div></div><div class="work-r">${editor}</div></div></div></div>`;
}
function hwHTML(q, i, openInPractice){
  var key = "w" + i;
  var open = openInPractice ? " open" : "";
  return `<div class="item${open}" id="${key}"><div class="item-head" onclick="toggle('${key}')"><span class="no">${i+1<10?"0":""}${i+1}</span><span class="it-title">${esc(q.t)} <span class="stars">${stars(q.star)}</span></span><span class="done-tag">已掌握</span><span class="arrow">▾</span></div><div class="item-body"><div class="hint">${esc(q.k)}</div>${learnBtn((((DATA.wdrel || {}).learn || {}).hw || [])[i])}${simRelHw(i)}<div class="desc">${esc(q.q)}</div><button class="btn" onclick="reveal('a${key}')">参考答案</button><pre id="a${key}" style="display:none">${esc(q.a)}</pre><div class="tip">易错点：${esc(q.tip)}</div><div class="mark"><label><input type="checkbox" ${done[key]?"checked":""} onchange="mark('${key}',this)"> 已掌握</label></div></div></div>`;
}
function updateStat(){
  var t=0;
  DATA.problems.forEach(function(p){ if(done["p"+p.order]) t++; });
  DATA.handwritten.forEach(function(q,i){ if(done["w"+i]) t++; });
  var a=DATA.problems.length+DATA.handwritten.length;
  var el=document.getElementById("stat"); if(el) el.innerHTML=t+" / "+a+" 项已掌握";
}
function buildP(){
  var h="",g=null;
  DATA.problems.forEach(function(p){
    if(p.group!==g){g=p.group;h+='<div class="group-h">'+GROUPNAME[g]+'</div>'}
    h += problemHTML(p, false);
  });
  document.getElementById("list-p").innerHTML=h;
  saveObj(CK, codes);
}
function buildW(){
  var h='<div class="group-h">期末最后一道大题 · 手写算法</div>';
  DATA.handwritten.forEach(function(q,i){ h += hwHTML(q,i,false); });
  document.getElementById("list-w").innerHTML=h;
}
function render(){
  buildP(); buildW();
  Object.keys(done).forEach(function(k){
    var el=document.getElementById(k);
    if(el && done[k]) el.classList.add("done");
  });
  updateStat();
}
/* ============ 错题推荐 + 一键刷题模式 ============ */
function recommendCode(excludePid){
  var ws = Object.keys(codeWrong).filter(function(pid){ return codeWrong[pid] && codeWrong[pid].w > 0 && pid !== excludePid; });
  ws.sort(function(a,b){ return (codeWrong[b].w||0) - (codeWrong[a].w||0); });
  if(ws.length){
    var pid = ws[0];
    var hit = DATA.problems.filter(function(x){ return x.pid === pid; })[0];
    if(hit) return {p: hit, reason: "错题优先：这题你之前错了 " + codeWrong[pid].w + " 次"};
  }
  var next = DATA.problems.filter(function(x){ return x.pid !== excludePid && !done["p"+x.order]; })[0];
  if(next) return {p: next, reason: "按顺序推进：下一道还没掌握的题"};
  var any = DATA.problems.filter(function(x){ return x.pid !== excludePid; })[0];
  return any ? {p: any, reason: "18 题都已掌握，巩固一题"} : null;
}
function recommendHw(excludeIdx){
  var ws = Object.keys(hwWrong).filter(function(k){ return hwWrong[k] && hwWrong[k].w > 0 && Number(k) !== excludeIdx; });
  ws.sort(function(a,b){ return (hwWrong[b].w||0) - (hwWrong[a].w||0); });
  if(ws.length){
    var wi = Number(ws[0]);
    if(DATA.handwritten[wi]) return {i: wi, reason: "错题优先：这题你之前答错过 " + hwWrong[ws[0]].w + " 次"};
  }
  for(var i=0;i<DATA.handwritten.length;i++){
    if(i !== excludeIdx && !done["w"+i]) return {i: i, reason: "按顺序推进：下一道还没掌握的题"};
  }
  for(var j=0;j<DATA.handwritten.length;j++){
    if(j !== excludeIdx) return {i: j, reason: "手写题都已掌握，巩固一题"};
  }
  return null;
}
function startQuizAdaptive(){
  MODE = "quiz";
  var ws = Object.keys(wrong).filter(function(k){ return wrong[k] && wrong[k].w > 0; });
  ws.sort(function(a,b){ return (wrong[b].w||0) - (wrong[a].w||0); });
  var qs = [], seen = {};
  ws.forEach(function(id){ QZ.forEach(function(q){ if(q.id === id && !seen[id]){ seen[id] = 1; qs.push(q); } }); });
  QZ.forEach(function(q){ if(!seen[q.id]) qs.push(q); });
  F = {paper:"all", tn:"all", onlyW:false, rnd:false};
  pool = qs; qi = 0; picked = null; revealed = false;
  renderQ();
}
function startWrongReview(){
  MODE = "quiz";
  F = {paper:"all", tn:"all", onlyW:true, rnd:false};
  buildPool();
}
function startPractice(type){
  if(type === "quiz"){
    MODE = "quiz"; CUR_CODE = null; CUR_HW = -1; CUR_BANK = -1;
    document.getElementById("practice").style.display = "none";
    document.getElementById("practice").innerHTML = "";
    pool = []; renderQ();
    tab("q");
    MODE = "quiz";
    startQuizAdaptive();
    window.scrollTo(0, 0);
    return;
  }
  if(type === "bank"){
    ensureBank(function(){
      MODE = "bank"; CUR_CODE = null; CUR_HW = -1; CUR_BANK = -1;
      document.getElementById("tabs").style.display = "none";
      document.getElementById("list-p").style.display = "none";
      document.getElementById("list-w").style.display = "none";
      document.getElementById("list-b").style.display = "none";
      document.getElementById("quiz").style.display = "none";
      document.getElementById("list-p").innerHTML = "";
      document.getElementById("list-w").innerHTML = "";
      document.getElementById("quiz").innerHTML = "";
      var lb = document.getElementById("list-b"); lb.innerHTML = ""; lb.removeAttribute("data-built");
      var pr0 = document.getElementById("practice");
      pr0.style.display = "";
      renderBankPractice(recommendBank(-1));
      if(pr0.scrollIntoView) pr0.scrollIntoView({block: "start"});
      window.scrollTo(0, 0);
    });
    return;
  }
  MODE = type; CUR_CODE = null; CUR_HW = -1; CUR_BANK = -1;
  document.getElementById("tabs").style.display = "none";
  document.getElementById("list-p").style.display = "none";
  document.getElementById("list-w").style.display = "none";
  document.getElementById("list-b").style.display = "none";
  document.getElementById("quiz").style.display = "none";
  document.getElementById("list-p").innerHTML = "";
  document.getElementById("list-w").innerHTML = "";
  document.getElementById("quiz").innerHTML = "";
  var lb2 = document.getElementById("list-b"); lb2.innerHTML = ""; lb2.removeAttribute("data-built");
  var pr = document.getElementById("practice");
  pr.style.display = "";
  if(type === "code") renderCodePractice(recommendCode(null));
  else if(type === "hw") renderHwPractice(recommendHw(-1));
  if(pr.scrollIntoView) pr.scrollIntoView({block:"start"});
}
function exitPractice(){
  var wasBank = (MODE === "bank"), wasHw = (MODE === "hw");
  MODE = ""; CUR_CODE = null; CUR_HW = -1; CUR_BANK = -1;
  document.getElementById("practice").style.display = "none";
  document.getElementById("practice").innerHTML = "";
  if(wasBank){ tab("b"); }
  else { tab(wasHw ? "w" : "p"); render(); buildPool(); }
  window.scrollTo(0, 0);
}
function practiceHead(title, doneN, totalN, wrongN){
  return `<div class="practice-head"><div><b>${title}</b><span class="pmeta">已掌握 ${doneN}/${totalN} · 错题 ${wrongN} 题</span></div><button class="btn ghost" onclick="exitPractice()">← 返回题目列表</button></div>`;
}
function renderCodePractice(rec){
  if(!rec){ document.getElementById("practice").innerHTML = practiceHead("一键刷题 · 课设代码", 0, DATA.problems.length, 0) + '<div class="reccard">没有可推荐的题。</div>'; return; }
  var p = rec.p; CUR_CODE = p.pid;
  var dn = DATA.problems.filter(function(x){ return !!done["p"+x.order]; }).length;
  document.getElementById("practice").innerHTML =
    practiceHead("一键刷题 · 课设代码", dn, DATA.problems.length, Object.keys(codeWrong).length)
    + `<div class="recline"><b>下一步推荐：</b>第 ${p.order} 题《${esc(p.title)}》 · ${esc(rec.reason)}</div>`
    + problemHTML(p, true)
    + `<div id="nextbox" class="reccard">在右侧代码里找到并填完标出的<b>【填空】</b>，点「▶ 一键测试」。全部用例通过会自动标为已掌握并推荐下一题。</div>`;
  var pr = document.getElementById("practice"); if(pr.scrollIntoView) pr.scrollIntoView({block:"start"});
}
function renderHwPractice(rec){
  if(!rec){ document.getElementById("practice").innerHTML = practiceHead("一键刷题 · 手写代码", 0, DATA.handwritten.length, 0) + '<div class="reccard">没有可推荐的题。</div>'; return; }
  var i = rec.i, q = DATA.handwritten[i]; CUR_HW = i;
  var dn = DATA.handwritten.filter(function(x,idx){ return !!done["w"+idx]; }).length;
  document.getElementById("practice").innerHTML =
    practiceHead("一键刷题 · 手写代码", dn, DATA.handwritten.length, Object.keys(hwWrong).length)
    + `<div class="recline"><b>下一步推荐：</b>第 ${i+1} 题《${esc(q.t)}》 · ${esc(rec.reason)}</div>`
    + hwHTML(q, i, true)
    + `<div class="reccard"><div class="qbtns"><button class="btn run" onclick="hwAnswer(true)">✓ 会了（我独立写出来了）</button> <button class="btn" style="border-color:#a11;color:#a11" onclick="hwAnswer(false)">✗ 不会（进错题，稍后重练）</button></div></div>`
    + `<div id="nextbox" class="reccard">先在纸上写，再点「参考答案」对照，然后按实际情况点上面的按钮。</div>`;
  var pr = document.getElementById("practice"); if(pr.scrollIntoView) pr.scrollIntoView({block:"start"});
}
function showNextBox(msg, rec, type){
  var box = document.getElementById("nextbox"); if(!box) return;
  if(!rec){ box.innerHTML = `<b>${esc(msg)}</b><div class="recnext">全部题目已掌握 🎉</div> <button class="btn ghost" onclick="exitPractice()">返回题目列表</button>`; return; }
  var label = type === "code" ? ("第 " + rec.p.order + " 题《" + rec.p.title + "》")
    : type === "bank" ? ("《" + rec.t.title + "》")
    : ("第 " + (rec.i+1) + " 题《" + DATA.handwritten[rec.i].t + "》");
  var call = type === "code" ? "renderCodePractice(recommendCode(CUR_CODE))"
    : type === "bank" ? "renderBankPractice(recommendBank(CUR_BANK))"
    : "renderHwPractice(recommendHw(CUR_HW))";
  box.innerHTML = `<b>${esc(msg)}</b><div class="recnext"><span class="rec-label">下一步推荐</span><span class="rectitle">${esc(label)}</span><span class="recreason">${esc(rec.reason)}</span></div><button class="btn run" onclick="${call}">▶ 刷下一题（推荐）</button> <button class="btn ghost" onclick="exitPractice()">返回列表</button>`;
}
function onBankJudgeDone(pid, allPass){
  var id = parseInt(pid.slice(1), 10), t = BMAP[id]; if(!t) return;
  var key = "b" + id, msg;
  if(allPass){
    done[key] = true; delete codeWrong[pid];
    msg = "✓ 全部用例通过，已自动标记「" + t.title + "」为已掌握";
  } else {
    codeWrong[pid] = {w: ((codeWrong[pid] && codeWrong[pid].w) || 0) + 1};
    msg = "✗ 还有用例没过，已记入错题本（这题错 " + codeWrong[pid].w + " 次）";
  }
  saveObj(KEY, done); saveObj(CWKEY, codeWrong); syncPush();
  var el = document.getElementById(key);
  if(el){ el.classList.toggle("done", !!done[key]); }
  var res = document.getElementById("jr_" + pid);
  if(res && res.innerHTML.indexOf("simbox") < 0){
    var h = allPass
      ? '<div class="simbox"><div class="st">已掌握 → 相似题巩固（同考点，点一下跳到那题）</div>' + simChipsInner(t.sim, id) + '</div>'
      : '<div class="simbox"><div class="st">这题没过 → 先刷同考点相似题（点一下跳到那题）</div>' + simChipsInner(t.sim, id) + '</div>';
    res.innerHTML += h;
  }
  updateBankStat();
  if(MODE === "bank" && pid === CUR_CODE){ showNextBox(msg, recommendBank(id), "bank"); }
}
function onJudgeDone(pid, allPass){
  if(pid.charAt(0) === "w"){ onBankJudgeDone(pid, allPass); return; }
  if(MODE !== "code" || pid !== CUR_CODE) return;
  var p = DATA.problems.filter(function(x){ return x.pid === pid; })[0]; if(!p) return;
  var key = "p" + p.order, msg;
  if(allPass){
    done[key] = true; delete codeWrong[pid]; msg = "✓ 全部用例通过，已自动标记「" + p.title + "」为已掌握";
    var el = document.getElementById(key);
    if(el){ el.classList.add("done"); var cb = el.querySelector("input[type=checkbox]"); if(cb) cb.checked = true; }
  } else {
    codeWrong[pid] = {w: ((codeWrong[pid] && codeWrong[pid].w) || 0) + 1};
    msg = "✗ 还有用例没过，已记入错题本（这题错 " + codeWrong[pid].w + " 次）";
  }
  saveObj(KEY, done); saveObj(CWKEY, codeWrong); syncPush(); updateStat();
  showNextBox(msg, recommendCode(pid), "code");
}
function hwAnswer(ok){
  if(MODE !== "hw" || CUR_HW < 0) return;
  var i = CUR_HW, key = "w" + i, msg;
  if(ok){
    done[key] = true; delete hwWrong[i]; msg = "✓ 已标记「" + DATA.handwritten[i].t + "」为已掌握";
    var el = document.getElementById(key);
    if(el){ el.classList.add("done"); var cb = el.querySelector("input[type=checkbox]"); if(cb) cb.checked = true; }
  } else {
    hwWrong[i] = {w: ((hwWrong[i] && hwWrong[i].w) || 0) + 1};
    msg = "✗ 已记入错题本（这题错了 " + hwWrong[i].w + " 次）";
  }
  saveObj(KEY, done); saveObj(HWKEY, hwWrong); syncPush(); updateStat();
  showNextBox(msg, recommendHw(i), "hw");
}
/* ================= 问答刷题 + 错题本 ================= */
var QZ = DATA.quiz;
/* ===== 舞动公开选择题 846（按需加载 quiz/wudong-mc.js）===== */
var WMC = null, MCMAP = {}, MC_SYNCED = false, __mcLoading = 0, __mcCbs = [];
function ensureMc(cb){
  if(WMC){ cb(); return; }
  if(__mcLoading){ __mcCbs.push(cb); return; }
  __mcLoading = 1; __mcCbs = [cb];
  var s = document.createElement("script"); s.src = "wudong-mc.js";
  s.onload = function(){
    WMC = window.WD_MC || []; MCMAP = {};
    WMC.forEach(function(m){ MCMAP[m.id] = m; });
    __mcLoading = 0; var cbs = __mcCbs; __mcCbs = [];
    cbs.forEach(function(f){ try{ f(); }catch(e){} });
  };
  s.onerror = function(){ __mcLoading = 0; __mcCbs = []; alert("公开选择题库加载失败，请检查网络后重试"); };
  document.head.appendChild(s);
}
function syncMcIntoQZ(){
  if(MC_SYNCED || !WMC) return;
  MC_SYNCED = true;
  WMC.forEach(function(m){ QZ.push({id: "m" + m.id, paper: "舞动", tn: "单选", q: m.q, o: m.o, a: m.a, e: m.e, topic: m.c, sim: m.sim, la: m.la || 0}); });
}
function mcSimBox(simIds){
  if(!WMC) return "";
  var h = "", n = 0;
  (simIds || []).forEach(function(id){ var m = MCMAP[id]; if(!m || n >= 3) return; n++; h += '<button class="simchip" onclick="openMcModal(' + id + ')">' + esc(m.title) + '</button>'; });
  if(!h) return "";
  return '<div class="simbox"><div class="st">相似题推荐（同考点，点开直接练）</div>' + h + '</div>';
}
function openMcModal(id){
  var m = MCMAP[id]; if(!m) return;
  var h = '<button class="modal-x" onclick="closeModal()">×</button>'
    + '<div class="qmeta"><span class="badge">相似题 · 舞动题库</span><span class="badge">' + esc(m.c || "") + '</span><span class="badge">' + esc(m.d || "") + '</span>' + (m.k ? '<span class="badge">' + esc(m.k) + '</span>' : '') + '</div>'
    + '<div class="qtext">' + esc(m.q) + '</div>' + learnBtn(m.la) + '<div id="mcopts">';
  m.o.forEach(function(o, i){ h += '<button class="opt" onclick="mcPick(' + id + ',' + i + ')">' + String.fromCharCode(65 + i) + '. ' + esc(o) + '</button>'; });
  h += '</div><div id="mcres"></div>';
  document.getElementById("modal-body").innerHTML = h;
  document.getElementById("modal").className = "modal on";
}
function mcPick(id, i){
  var m = MCMAP[id]; if(!m) return;
  var btns = document.querySelectorAll("#mcopts .opt");
  for(var k = 0; k < btns.length; k++){ btns[k].disabled = true; if(k === m.a) btns[k].className = "opt right"; else if(k === i) btns[k].className = "opt wrong"; }
  var ok = i === m.a;
  var h = '<div class="qexp">' + (ok ? "✓ 答对了" : "✗ 答错了，正确答案是 " + String.fromCharCode(65 + m.a)) + (m.e ? '　解析：' + esc(m.e) : '') + '</div>';
  h += mcSimBox(m.sim);
  document.getElementById("mcres").innerHTML = h;
}
function closeModal(){ document.getElementById("modal").className = "modal"; }
var wrong = loadObj(WKEY); // id -> {w:错次, s:连对}
var codeWrong = loadObj(CWKEY);
var hwWrong = loadObj(HWKEY);
function saveWrong(){
  saveObj(WKEY, wrong);
  syncPush();
}

/* ---- 云端同步（自建服务器 /api/wb）----
   填「同步ID」后启用：同一 ID 在多台设备共享 错题本 + 已掌握 + 代码草稿。
   注意：同步ID 即凭证，请勿使用学号/姓名等容易被猜到的字符串。 */
var WB_API = JUDGE_API;
var syncTimer = null, syncing = false, syncDirty = false, pullSeq = 0;
var SYNC_BASES = {wrong: WKEY, done: KEY, codes: CK, cw: CWKEY, hw: HWKEY};

function syncable(){ return !!(WB_API && token && uid); }
function authHeaders(){
  var h = {"Content-Type": "application/json"};
  if(token) h["Authorization"] = "Bearer " + token;
  return h;
}
function secMem(){ return {wrong: wrong, done: done, codes: codes, cw: codeWrong, hw: hwWrong}; }
/* 同步包 v3：{v:3, data:{sec:{k:v|null}}, ts:{sec:{k:毫秒}}}，null = 删除墓碑 */
function packData(){
  var mem = secMem(), out = {}, outT = {};
  ["wrong","done","codes","cw","hw"].forEach(function(s){
    var d = mem[s] || {}, t = loadTs(SYNC_BASES[s]), od = {}, ot = {}, keys = {};
    Object.keys(d).forEach(function(k){ keys[k] = 1; });
    Object.keys(t).forEach(function(k){ keys[k] = 1; });
    Object.keys(keys).forEach(function(k){
      od[k] = Object.prototype.hasOwnProperty.call(d, k) ? d[k] : null;
      ot[k] = t[k] || 0;
    });
    out[s] = od; outT[s] = ot;
  });
  return {v: 3, data: out, ts: outT};
}
function syncPush(){
  if(!syncable()) return;
  clearTimeout(syncTimer);
  syncTimer = setTimeout(pushNow, 1200);
}
function refreshBySync(){
  if(MODE === "code" || MODE === "hw"){ updateStat(); }
  else if(!MODE){ buildPool(); render(); }
}
function pushNow(){
  syncTimer = null;
  if(!syncable()) return;
  if(syncing){ syncDirty = true; return; }
  syncing = true;
  var my = uid, myTok = token;
  fetch(WB_API + "/api/wb", {
    method: "PUT",
    headers: authHeaders(),
    body: JSON.stringify({data: packData()})
  }).then(function(r){
    return r.json().catch(function(){ return {}; }).then(function(j){ return {ok: r.ok, st: r.status, j: j}; });
  }).then(function(o){
    if(!o.ok){
      if(o.st === 401){ authExpired(); return; }
      syncStatus("同步失败 " + o.st + (o.st === 413 ? "（数据过大）" : ""), 1);
      return;
    }
    var ch = 0;
    if(o.j && o.j.v === 3){ ch = mergeData(o.j); }   // 服务端按时间戳合并后的权威结果
    if(ch) refreshBySync();
    if(uid === my && token === myTok) syncStatus("✓ 已同步 " + new Date().toLocaleTimeString(), 0);
  }).catch(function(){
    syncStatus("服务器连不上，已存本机", 1);
  }).then(function(){
    syncing = false;
    if(syncDirty && uid === my){ syncDirty = false; syncPush(); }
  });
}
function mergeV3(d){
  var changed = 0, mem = secMem();
  ["wrong","done","codes","cw","hw"].forEach(function(s){
    var rd = (d.data && d.data[s]) || {}, rt = (d.ts && d.ts[s]) || {};
    var base = SYNC_BASES[s], obj = mem[s] || {}, ts = loadTs(base), hit = false, keys = {};
    Object.keys(rd).forEach(function(k){ keys[k] = 1; });
    Object.keys(rt).forEach(function(k){ keys[k] = 1; });
    Object.keys(keys).forEach(function(k){
      var rts = Number(rt[k] || 0), lts = Number(ts[k] || 0);
      if(rts > lts){
        if(rd[k] === null || rd[k] === undefined){ if(Object.prototype.hasOwnProperty.call(obj, k)) delete obj[k]; }
        else { obj[k] = rd[k]; }
        ts[k] = rts; hit = true; changed++;
      }
    });
    if(hit){
      mem[s] = obj;
      try { localStorage.setItem(skey(base), JSON.stringify(obj)); } catch(e){}
      saveTs(base, ts);
    }
  });
  if(changed){ wrong = mem.wrong; done = mem.done; codes = mem.codes; codeWrong = mem.cw; hwWrong = mem.hw; }
  return changed;
}
function mergeData(d){
  if(!d || typeof d !== "object") return 0;
  if(d.v === 3 && d.data && d.ts) return mergeV3(d);
  /* 兼容旧格式（v1 错题表 / v2 整包）：只补本地空缺，时间戳记为 1（低于任何本机新写入） */
  var changed = 0, rw, rd, rc, rcw, rhw;
  if(d.v === 2 && d.wrong && typeof d.wrong === "object"){
    rw = d.wrong; rd = d.done || {}; rc = d.codes || {}; rcw = d.cw || {}; rhw = d.hw || {};
  } else {
    rw = d; rd = {}; rc = {}; rcw = {}; rhw = {};
  }
  function put(base, obj, k, v){
    var ts = loadTs(base);
    if(ts[k] && ts[k] > 1) return;
    if(Object.prototype.hasOwnProperty.call(obj, k)) return;
    obj[k] = v; ts[k] = 1; saveTs(base, ts); changed++;
    try { localStorage.setItem(skey(base), JSON.stringify(obj)); } catch(e){}
  }
  Object.keys(rw).forEach(function(k){
    var r = rw[k]; if(!r || typeof r !== "object") return;
    var ts = loadTs(WKEY);
    if(!wrong[k]){ wrong[k] = {w: r.w || 0, s: r.s || 0}; ts[k] = 1; saveTs(WKEY, ts); changed++; }
    else if((r.w || 0) > (wrong[k].w || 0)){ wrong[k] = {w: r.w || 0, s: Math.max(r.s || 0, wrong[k].s || 0)}; ts[k] = 1; saveTs(WKEY, ts); changed++; }
  });
  Object.keys(rd).forEach(function(k){ if(rd[k]) put(KEY, done, k, true); });
  Object.keys(rc).forEach(function(k){ if(typeof rc[k] === "string" && rc[k]) put(CK, codes, k, rc[k]); });
  Object.keys(rcw).forEach(function(k){ var r = rcw[k]; if(r && typeof r === "object") put(CWKEY, codeWrong, k, {w: r.w || 0}); });
  Object.keys(rhw).forEach(function(k){ var r = rhw[k]; if(r && typeof r === "object") put(HWKEY, hwWrong, k, {w: r.w || 0}); });
  return changed;
}
function syncPull(silent){
  if(!syncable()){ if(!silent) syncStatus("请先登录账号", 1); return; }
  var my = uid, seq = ++pullSeq;
  fetch(WB_API + "/api/wb", {headers: authHeaders()})
    .then(function(r){ return r.ok ? r.json() : Promise.reject(r.status); })
    .then(function(j){
      if(seq !== pullSeq || my !== uid) return;
      var changed = mergeData(j.data || {});
      if(changed){
        refreshBySync();
        syncStatus("✓ 已拉取（合并 " + changed + " 项）", 0);
        syncPush();
      } else {
        syncStatus("✓ 已是最新", 0);
      }
    })
    .catch(function(e){
      if(seq !== pullSeq) return;
      if(e === 401){ authExpired(); return; }
      syncStatus("拉取失败 " + e, 1);
    });
}
function syncStatus(t, isErr){
  var el = document.getElementById("wsynctip");
  if(el){ el.textContent = t; el.style.color = isErr ? "#a11" : "var(--mid)"; }
}
function syncNow(){ if(!syncable()) return; syncStatus("同步中…", 0); syncPull(); }
function loadAll(){
  done = loadObj(KEY); codes = loadObj(CK); wrong = loadObj(WKEY);
  codeWrong = loadObj(CWKEY); hwWrong = loadObj(HWKEY);
}
function resetPracticeUI(){
  if(MODE || CUR_CODE || CUR_HW >= 0){
    MODE = ""; CUR_CODE = null; CUR_HW = -1;
    var pr = document.getElementById("practice");
    if(pr){ pr.style.display = "none"; pr.innerHTML = ""; }
    var tb = document.getElementById("tabs"); if(tb) tb.style.display = "";
  }
}
function rawKeyFor(base, id){ return id ? base + "::" + id : base; }
/* 换账号时，把本机匿名/旧同步ID 的数据带入空的账号空间（已有账号数据则不覆盖） */
function carryOldData(oldUid){
  if(oldUid === uid) return;
  var bases = [KEY, CK, WKEY, CWKEY, HWKEY], hasOld = false, i;
  for(i = 0; i < bases.length; i++){
    try { if(localStorage.getItem(rawKeyFor(bases[i], oldUid))) { hasOld = true; break; } } catch(e){}
  }
  if(!hasOld) return;
  for(i = 0; i < bases.length; i++){
    try { if(localStorage.getItem(skey(bases[i]))) return; } catch(e){}
  }
  var now = Date.now();
  for(i = 0; i < bases.length; i++){
    var b = bases[i], raw = null;
    try { raw = localStorage.getItem(rawKeyFor(b, oldUid)); } catch(e){}
    if(raw === null) continue;
    try { localStorage.setItem(skey(b), raw); } catch(e){ continue; }
    var obj = {}, ts = {};
    try { obj = JSON.parse(raw) || {}; } catch(e){}
    Object.keys(obj).forEach(function(k){ ts[k] = now; });
    saveTs(b, ts);
  }
}
function applyAuth(j){
  var oldUid = uid;
  token = j.token || ""; uname = j.name || ""; uid = j.uid || ("a:" + uname);
  try { localStorage.setItem(TKEY, token); localStorage.setItem(NKEY, uname); localStorage.setItem(UIDKEY, uid); } catch(e){}
  carryOldData(oldUid);
  pullSeq++;
  loadAll();
  resetPracticeUI();
  buildPool(); render();
  syncStatus("✓ 已登录：" + uname + "，正在同步…", 0);
  syncPull();
}
function authReq(path, body){
  return fetch(WB_API + path, {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)
  }).then(function(r){
    return r.json().catch(function(){ return {}; }).then(function(j){
      if(!r.ok) throw new Error(j.error || ("HTTP " + r.status));
      return j;
    });
  });
}
function doAuth(mode){
  var uEl = document.getElementById("wuser"), pEl = document.getElementById("wpass");
  var name = uEl ? uEl.value.trim() : "";
  var pass = pEl ? pEl.value : "";
  if(name.length < 2){ syncStatus("用户名至少 2 位", 1); return; }
  if(pass.length < 6){ syncStatus("密码至少 6 位", 1); return; }
  var isReg = (mode === 2);
  syncStatus(isReg ? "注册中…" : "登录中…", 0);
  authReq(isReg ? "/api/auth/register" : "/api/auth/login", {name: name, password: pass})
    .then(applyAuth)
    .catch(function(e){ syncStatus((isReg ? "注册失败：" : "登录失败：") + e.message, 1); });
}
function authExpired(){
  token = ""; uname = ""; uid = "";
  try { localStorage.removeItem(TKEY); localStorage.removeItem(NKEY); localStorage.removeItem(UIDKEY); } catch(e){}
  pullSeq++;
  loadAll(); resetPracticeUI();
  buildPool(); render();
  syncStatus("登录已过期，请重新登录", 1);
}
function doLogout(){
  var t = token;
  if(t && WB_API){
    fetch(WB_API + "/api/auth/logout", {method: "POST", headers: {"Authorization": "Bearer " + t}}).catch(function(){});
  }
  token = ""; uname = ""; uid = "";
  try { localStorage.removeItem(TKEY); localStorage.removeItem(NKEY); localStorage.removeItem(UIDKEY); } catch(e){}
  pullSeq++;
  loadAll(); resetPracticeUI();
  buildPool(); render();
  syncStatus("已退出，进度仍保存在本机", 0);
}
function verifySession(){
  fetch(WB_API + "/api/auth/me", {headers: authHeaders()})
    .then(function(r){ if(!r.ok) throw r.status; return r.json(); })
    .then(function(j){ uname = j.name || uname; try { localStorage.setItem(NKEY, uname); } catch(e){} syncPull(true); })
    .catch(function(){ authExpired(); });
}

var F = {paper:"all", tn:"all", onlyW:false, rnd:false};
var pool = [], qi = 0, picked = null, revealed = false;

function buildPool(){
  pool = QZ.filter(function(q){
    if(F.paper!=="all" && q.paper!==F.paper) return false;
    if(F.tn!=="all" && q.tn!==F.tn) return false;
    if(F.onlyW && !wrong[q.id]) return false;
    return true;
  });
  if(F.rnd) pool.sort(function(){return Math.random()-.5});
  qi = 0; picked = null; revealed = false;
  renderQ();
}
function selChip(kind, val){
  if(kind==="paper") F.paper = (F.paper===val?"all":val);
  else if(kind==="tn") F.tn = (F.tn===val?"all":val);
  else F.onlyW = !F.onlyW;
  if(F.paper === "舞动" && !WMC){ ensureMc(function(){ syncMcIntoQZ(); buildPool(); }); return; }
  buildPool();
}
function toggleRnd(){ F.rnd=!F.rnd; buildPool(); }
function nextQ(){ qi++; picked=null; revealed=false; renderQ(); }

function recWrong(id){
  var r = wrong[id] || {w:0,s:0};
  r.w++; r.s = 0; wrong[id] = r; saveWrong();
}
function recRight(id){
  if(!wrong[id]) return;
  wrong[id].s++;
  if(wrong[id].s >= 2){ delete wrong[id]; } // 连对2次 → 消灭
  saveWrong();
}
function answerQ(i){
  if(picked!==null) return;
  picked = i;
  var q = pool[qi];
  if(i === q.a){ recRight(q.id); } else { recWrong(q.id); }
  renderQ();
}
function selfJudge(ok){
  var q = pool[qi];
  if(ok){ recRight(q.id); } else { recWrong(q.id); }
  renderQ();
}
function filterHTML(){
  var papers=["一","二","三","四","五"], tns=["单选","判断","填空","解答"];
  var h="";
  if(WB_API){
    if(token && uid){
      h+='<div class="qsync"><span>已登录：<b>'+esc(uname||uid)+'</b></span>'
        +'<button class="btn" onclick="syncNow()">立即同步</button>'
        +'<button class="btn ghost" onclick="doLogout()">退出</button><span id="wsynctip"></span></div>';
    } else {
      h+='<div class="qsync"><span>账号（登录后跨设备同步错题本/已掌握/代码）：</span>'
        +'<input id="wuser" maxlength="20" placeholder="用户名" autocomplete="username">'
        +'<input id="wpass" type="password" maxlength="72" placeholder="密码（至少 6 位）" autocomplete="current-password" onkeydown="if(event.keyCode==13)doAuth(1)">'
        +'<button class="btn" onclick="doAuth(1)">登录</button>'
        +'<button class="btn ghost" onclick="doAuth(2)">注册</button>'
        +'<span id="wsynctip"></span></div>';
    }
  }
  h+='<div class="qfilters"><span style="font-size:12px;color:var(--mid);align-self:center">卷：</span>';
  h+='<button class="chip '+(F.paper==="all"?"on":"")+'" onclick="selChip(\\'paper\\',\\'all\\')">全部</button>';
  papers.forEach(function(p){ h+='<button class="chip '+(F.paper===p?"on":"")+'" onclick="selChip(\\'paper\\',\\''+p+'\\')">卷'+p+'</button>'; });
  h+='<button class="chip '+(F.paper==="舞动"?"on":"")+'" onclick="selChip(\\'paper\\',\\'舞动\\')">舞动题库 846</button>';
  h+='<span style="font-size:12px;color:var(--mid);align-self:center;margin-left:8px">题型：</span>';
  h+='<button class="chip '+(F.tn==="all"?"on":"")+'" onclick="selChip(\\'tn\\',\\'all\\')">全部</button>';
  tns.forEach(function(t){ h+='<button class="chip '+(F.tn===t?"on":"")+'" onclick="selChip(\\'tn\\',\\''+t+'\\')">'+t+'</button>'; });
  h+='<button class="chip warn-c '+(F.onlyW?"on":"")+'" onclick="selChip(\\'w\\')">错题重练 '+Object.keys(wrong).length+'</button>';
  h+='<button class="chip '+(F.rnd?"on":"")+'" onclick="toggleRnd()">乱序</button>';
  h+='</div>';
  return h;
}
function renderQ(){
  var nw = Object.keys(wrong).length;
  var h = filterHTML();
  h+='<div class="qfoot"><span>本组 <b>'+pool.length+'</b> 题</span><span>错题本 <b>'+nw+'</b> 题</span><span>已完成 <b>'+(qi)+'</b> / '+pool.length+'</span></div>';
  if(!pool.length){
    h+='<div class="qdone"><div class="big">'+(F.onlyW ? "🎉 错题全部消灭！" : "该筛选条件下没有题目")+'</div>'
      +'<button class="btn" onclick="selChip(\\'w\\')">返回全部刷题</button></div>';
    document.getElementById("quiz").innerHTML=h;
    return;
  }
  if(qi >= pool.length){
    var ws = Object.keys(wrong).filter(function(k){ return wrong[k] && wrong[k].w > 0; });
    ws.sort(function(a,b){ return (wrong[b].w||0) - (wrong[a].w||0); });
    h+='<div class="qdone"><div class="big">本组刷完 ✓</div><div class="qexp">答错的已自动进错题本；错题连对 2 次自动消灭。</div>';
    if(ws.length){
      h+='<div class="reccard"><b>根据你的错题推荐下一步：</b>错题本共 '+ws.length+' 题，优先重练错得最多的题。<div class="recnext"><span class="rec-label">下一步推荐</span><span class="rectitle">只刷这 '+ws.length+' 道错题</span></div><button class="btn run" onclick="startWrongReview()">▶ 下一步：只刷错题（'+ws.length+'）</button> <button class="btn ghost" onclick="startQuizAdaptive()">全部再刷一轮</button></div>';
    } else {
      h+='<div class="reccard">本轮没有错题 🎉 <button class="btn run" onclick="startQuizAdaptive()">▶ 再刷一轮</button> <button class="btn ghost" onclick="exitPractice()">返回</button></div>';
    }
    h+='</div>';
    document.getElementById("quiz").innerHTML=h;
    return;
  }
  var q = pool[qi];
  var wr = wrong[q.id];
  var qtext = esc(q.q);
  if(q.tn === "填空") qtext = qtext.replace(/_{2,}/g, function(m){ return '<span class="blankmark">'+m+'</span>'; });
  h+='<div class="qcard">'
    +'<div class="qmeta">'+(q.paper==="舞动"?'<span class="badge">舞动题库</span>':'<span class="badge">卷'+q.paper+'</span>')+'<span class="badge">'+q.tn+'</span>'
    +(q.topic?'<span class="badge">'+esc(q.topic)+'</span>':'')
    +(wr?'<span class="badge bad">已错 '+wr.w+' 次</span>':'')
    +'<span style="margin-left:auto">第 '+(qi+1)+' / '+pool.length+' 题</span></div>'
    +learnBtn(q.la)
    +'<div class="qtext">'+qtext+'</div>';
  if(q.o){ // 单选/判断：即点即判
    q.o.forEach(function(o,i){
      var cls="opt", dis="";
      if(picked!==null){
        dis="disabled";
        if(i===q.a) cls+=" right";
        else if(i===picked) cls+=" wrong";
      }
      h+='<button class="'+cls+'" '+dis+' onclick="answerQ('+i+')">'+String.fromCharCode(65+i)+'. '+esc(o)+'</button>';
    });
    if(picked!==null){
      var ok = picked===q.a;
      h+='<div class="qexp">'+(ok?"✓ 答对了":"✗ 答错了，已记入错题本")+(q.e?'　解析：'+esc(q.e):'')+'</div>';
      if(!ok && q.sim) h += mcSimBox(q.sim);
      h+='<div class="qbtns"><button class="btn" onclick="nextQ()">'+(qi+1<pool.length?"下一题 →":"看结果")+'</button></div>';
    }
  } else { // 填空/解答：自评
    if(!revealed){
      h+='<div class="qbtns"><button class="btn" onclick="revealed=true;renderQ()">先想好/写好，再对答案 →</button></div>';
    } else {
      h+='<div class="qans">'+esc(String(q.a))+(q.e?'<br><br>要点：'+esc(q.e):'')+'</div>'
        +'<div class="qbtns"><button class="btn" onclick="selfJudge(true)">✓ 会了</button>'
        +'<button class="btn" style="border-color:#a11;color:#a11" onclick="selfJudge(false)">✗ 不会（进错题本）</button></div>';
    }
  }
  h+='</div>';
  document.getElementById("quiz").innerHTML=h;
}
buildPool();
render();
if(token && uid && WB_API) verifySession();
</script>
</body>
</html>
"""
out = os.path.join(ROOT, "quiz", "codesign.html")
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write(html)
print("written", out, len(html), "chars,", len(problems), "problems,", len(HANDWRITTEN), "handwritten,", len(quiz), "quiz")

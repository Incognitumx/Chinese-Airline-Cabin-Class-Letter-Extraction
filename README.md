# CabinClassLetterExtraction

航空公司订座舱位字母提取与舱室等级映射工具。

本项目用于从航空公司官网、会员规则页面、公开接口或 PDF 文件中提取订座舱位代码（Booking Class），并转换为统一的舱室等级映射，为企业差旅审核、机票合规校验和报销辅助提供基础数据。

---

## 1. 项目背景

机票、电子客票或行程数据中经常只提供一个订座舱位代码，例如：

```text
F
J
C
Y
M
W
```

但不同航空公司对相同字母的定义并不完全一致。某个字母在一家航司中可能属于公务舱，在另一家航司中可能属于经济舱、舒适经济舱或其他特殊舱位。

因此，不能只依赖一套全局字母规则判断舱室等级，必须结合：

```text
航空公司代码 + 订座舱位代码
```

共同确定最终舱室等级。

本项目的目标是从各航空公司的公开页面中自动提取映射关系，并统一转换为结构化结果。

---

## 2. 当前功能

项目目前支持：

- 从配置文件加载航空公司数据源；
- 根据配置自动选择 Collector；
- 获取静态 HTML、动态网页、JSON API 或 PDF 数据；
- 调用对应航司 Parser；
- 提取订座舱位代码；
- 映射为头等舱、公务舱、舒适经济舱、经济舱等等级；
- 处理逗号、顿号、斜杠等组合代码；
- 处理 HTML 表格中的 `rowspan`；
- 对重复结果进行去重；
- 单独测试指定航司；
- 汇总全部航司结果；
- 导出 Excel。

整体流程：

```text
航司座位代码等级对照表.txt
            ↓
       url_loader
            ↓
      AirlineSource
            ↓
        Collector
            ↓
HTML / Browser HTML / JSON / PDF bytes
            ↓
          Parser
            ↓
     CabinMapping[]
            ↓
      ExcelExporter
            ↓
    cabin_mapping.xlsx
```

---

## 3. 当前支持的航空公司

| 航司代码 | 航空公司 | 数据获取方式 | Parser | 状态 |
|---|---|---|---|---|
| CA | 中国国际航空 | JSON API | `airchina` | 已完成 |
| MU | 中国东方航空 | HTML | `ceair` | 已完成 |
| CZ | 中国南方航空 | Playwright + iframe | `csair` | 已完成 |
| KN | 中国联合航空 | HTML + 人工维护分类 | `flycua` | 已完成 |
| HU | 海南航空 | JSON API | `hnair` | 已完成 |
| HO | 吉祥航空 | PDF | `juneyaoair` | 已完成 |
| SC | 山东航空 | HTML 表格 | `shandongair` | 已完成 |
| ZH | 深圳航空 | HTML 表格 | `shenzhenair` | 已完成 |
| JD | 首都航空 | JSON API | `capitalair` | 已完成 |
| MF | 厦门航空 | HTML 表格 | `xiamenair` | 已完成 |
| 3U | 四川航空 | Playwright 动态页面 | `sichuanair` | 已完成 |
| 9C | 春秋航空 | HTML 文本 | `springair` | 已完成 |

---

## 4. 支持的数据源类型

### 4.1 HTML

适用于页面源码中直接包含表格或正文内容的航司。

示例：

- 中国东方航空；
- 中国联合航空；
- 山东航空；
- 深圳航空；
- 厦门航空；
- 春秋航空。

处理流程：

```text
requests
   ↓
HTMLCollector
   ↓
BeautifulSoup
   ↓
Parser
```

---

### 4.2 Browser

适用于页面依赖 JavaScript 动态渲染、iframe 或异步加载的航司。

示例：

- 中国南方航空；
- 四川航空。

处理流程：

```text
Playwright
   ↓
等待页面渲染
   ↓
检查主页面及 frame
   ↓
选择目标 HTML
   ↓
BeautifulSoup
```

---

### 4.3 API

适用于官网前端通过接口获取 JSON 数据的航司。

示例：

- 中国国际航空；
- 海南航空；
- 首都航空。

处理流程：

```text
ApiCollector
   ↓
requests.get(url, params=params)
   ↓
JSON
   ↓
Parser
```

---

### 4.4 PDF

适用于航司以会员手册、积分规则或说明文件形式发布舱位信息的情况。

示例：

- 吉祥航空。

处理流程：

```text
PdfCollector
   ↓
PDF bytes
   ↓
PyMuPDF
   ↓
文本提取
   ↓
Parser
```

---

## 5. 项目目录结构

```text
CabinClassLetterExtraction/
│
├── main.py
├── test_single_airline.py
├── 航司座位代码等级对照表.txt
├── requirements.txt
├── README.md
│
├── models/
│   └── cabin.py
│
├── parsers/
│   ├── __init__.py
│   ├── base_parser.py
│   ├── airchina_parser.py
│   ├── ceair_parser.py
│   ├── csair_parser.py
│   ├── flycua_parser.py
│   ├── hnair_parser.py
│   ├── capitalair_parser.py
│   ├── juneyaoair_parser.py
│   ├── shandongair_parser.py
│   ├── shenzhenair_parser.py
│   ├── xiamenair_parser.py
│   ├── sichuanair_parser.py
│   └── springair_parser.py
│
├── services/
│   ├── url_loader.py
│   └── collectors/
│       ├── __init__.py
│       ├── html_collector.py
│       ├── api_collector.py
│       ├── browser_collector.py
│       └── pdf_collector.py
│
├── exporters/
│   └── excel_exporter.py
│
└── output/
```

实际目录应以当前项目文件为准。

---

## 6. 核心数据模型

### 6.1 AirlineSource

用于描述单个航空公司的数据源。

典型字段：

```python
airline_code
airline_name
collector_name
parser_name
source_url
params
```

其中 `params` 用于保存 API 请求参数，例如：

```python
{
    "carrier": "HU",
    "segtyp": "D"
}
```

---

### 6.2 CabinMapping

用于保存最终舱位映射结果。

典型字段：

```python
airline_code
airline_name
booking_class
cabin_level
source_url
source_type
```

示例：

```text
ZH J 公务舱
ZH G 舒适经济舱
ZH Y 经济舱
```

---

## 7. 配置文件格式

配置文件：

```text
航司座位代码等级对照表.txt
```

基础格式：

```text
航司代码|航司名称|collector|parser|URL
```

带 API 参数时：

```text
航司代码|航司名称|collector|parser|URL|key=value&key=value
```

示例：

```text
MU|中国东方航空|html|ceair|https://...
CZ|中国南方航空|browser|csair|https://...
HO|吉祥航空|pdf|juneyaoair|https://...
HU|海南航空|api|hnair|https://ffp.hnair.com/FFPClub/baseInfoController/queryQpQs|carrier=HU&segtyp=D
JD|首都航空|api|capitalair|https://ffp.hnair.com/FFPClub/baseInfoController/queryQpQs|carrier=JD&segtyp=D
```

注意：

- 前五列必填；
- 第六列 `params` 可选；
- 第三列必须与 `COLLECTOR_REGISTRY` 中名称一致；
- 第四列必须与 `PARSER_REGISTRY` 中名称一致；
- HTML 页面不能误写成 `api`；
- API 配置必须填写真实接口 URL，不能填写展示页面 URL；
- 配置文件中不建议出现重复航司代码；
- 第六列存在时，`url_loader.py` 不能再用固定五变量解包；
- `params` 应通过配置解析，不应在 `url_loader.py` 中写航司专属判断。

---

## 8. 安装与运行

### 8.1 创建 Python 环境

推荐 Python 3.11。

```bash
conda create -n codex-ai python=3.11
conda activate codex-ai
```

---

### 8.2 安装依赖

```bash
pip install -r requirements.txt
```

主要依赖包括：

```text
requests
beautifulsoup4
openpyxl
playwright
pymupdf
```

如果暂时没有 `requirements.txt`：

```bash
pip install requests beautifulsoup4 openpyxl playwright pymupdf
```

---

### 8.3 安装 Playwright 浏览器

```bash
playwright install chromium
```

注意：

- 浏览器包体积较大；
- 网络较慢时可能耗时较长；
- 下载过程中的剩余时间可能不准确；
- 国内网络环境可能出现镜像超时；
- 成功安装后通常不需要重复执行。

---

### 8.4 单航司测试

在test_single_airline.py中修改：

```python
target_airline = "XX"
```

运行：

```bash
python test_single_airline.py
```

单航司测试适用于：

- 检查配置；
- 检查 Collector；
- 检查数据类型；
- 检查 Parser 注册；
- 调试单个网页；
- 避免每次都运行全部航司。

---

### 8.5 全量运行

```bash
python main.py
```

程序会：

1. 读取全部航司配置；
2. 依次获取数据；
3. 调用对应 Parser；
4. 汇总成功结果；
5. 对失败航司打印错误并继续；
6. 最后统一导出 Excel。

---

## 9. Collector 与 Parser 的职责

### Collector

Collector 只负责获取原始数据。

```text
HTMLCollector    → str
BrowserCollector → str
ApiCollector     → dict
PdfCollector     → bytes
```

Collector 不负责理解舱位规则。

### Parser

Parser 只负责：

```text
原始数据
   ↓
结构化 CabinMapping[]
```

Parser 不负责下载网页。

---

## 10. 新增航空公司流程

### 第一步：找到可靠数据源

推荐优先级：

```text
JSON API
   ↓
静态 HTML
   ↓
动态网页
   ↓
PDF
   ↓
人工维护
```

不要因为浏览器中看到了表格，就默认 `requests` 一定能获取到。应先确认表格是否来自：

- JavaScript；
- iframe；
- AJAX；
- 隐藏 API；
- PDF；
- 页面后加载组件。

### 第二步：增加配置

```text
XX|某航空|html|newair|URL
```

### 第三步：创建 Parser

```text
parsers/newair_parser.py
```

### 第四步：注册 Parser

在：

```text
parsers/__init__.py
```

中导入并加入：

```python
PARSER_REGISTRY
```

### 第五步：单航司测试

```python
target_airline = "XX"
```

### 第六步：确认后再运行 main

---

## 11. 各航司特殊说明

### 11.1 中国南方航空 CZ

南航页面是动态页面，真实内容位于 iframe 中。

注意：

- `requests` 只能获取页面框架；
- 需要 Playwright；
- 必须遍历 `page.frames`；
- 不能只判断页面标题；
- 页面中存在多张表；
- 必须锁定真正的订座舱位映射表；
- `rowspan` 会导致后续行省略舱室名称；
- 一行可能包含多个订座代码；
- Parser 必须处理 `/`、`,` 等分隔符。

---

### 11.2 中国联合航空 KN

目前未找到一张完整公开的“订座舱位字母—舱室等级”对应表。

当前 `flycua_parser.py` 根据可获取页面内容和既有业务经验进行大致分类。

如需修改规则，请访问：

```text
/parsers/flycua_parser.py
```

注意：

- 这是当前项目中少数人工维护规则；
- 不要将该规则直接复制给其他航司；
- 航司规则发生变化时，需要人工复核。

---

### 11.3 海南航空 HU

海南航空展示页面通过隐藏接口获取 JSON：

```text
/FFPClub/baseInfoController/queryQpQs
```

请求参数：

```text
carrier=HU
segtyp=D
```

注意：

- config 必须填写接口地址，不是展示页面地址；
- `ApiCollector.fetch()` 必须接收 `params`；
- `main.py` 和单测都必须传入 `source.params`；
- API 可能返回同一字母对应多个类别；
- 这可能与历史规则、生效日期或不同产品有关；
- 当前模型没有完整表达时间条件时，不应随意删除冲突。

---

### 11.4 首都航空 JD

首都航空与海南航空使用相同的数据接口结构。

当前实现：

```text
CapitalAirParser
   ↓
继承 HnairParser
```

优点：

- 复用 JSON 解析逻辑；
- 保留独立 Parser 入口；
- 以后首都航空出现特殊规则时，可单独覆盖。

配置参数：

```text
carrier=JD
segtyp=D
```

---

### 11.5 吉祥航空 HO

吉祥航空使用 PDF 数据源。

注意：

- `PdfCollector` 返回 `bytes`；
- 保存 PDF 调试文件时必须使用：

```python
open("debug.pdf", "wb")
```

不能写成：

```python
open("debug.txt", "w", encoding="utf-8")
```

否则会出现：

```text
TypeError: write() argument must be str, not bytes
```

PDF 文本由 PyMuPDF 提取。

Parser 应从 PDF 实际文本中解析，不应把公务舱和经济舱字母列表直接硬编码到代码中。

---

### 11.6 山东航空 SC

山东航空表格中存在：

```text
B,M,U
H,Q,V
W,S,T
```

等组合写法。

注意：

- 正则不能只接受单字母；
- 不能只支持 `/`；
- 应统一处理英文逗号、中文逗号、顿号和斜杠；
- 山东航空存在“高级经济舱”等分类，应保留原始等级。

推荐：

```python
re.split(r"[,/]", clean_line)
```

或更完整地统一分隔符后再拆分。

---

### 11.7 深圳航空 ZH

深圳航空页面存在多张类似表格。

注意：

- 通过“舱位等级”和“订座舱位代码”筛选目标表；
- 支持 `/` 分隔；
- 处理 `rowspan`；
- 多张表的结果需要去重；
- Parser 中不应重复打印全部明细，明细由测试脚本统一输出。

深圳航空使用通用舱室判断：

```python
normalized.endswith("舱")
or normalized.endswith("舱位")
```

这可以识别：

```text
公务舱
舒适经济舱
经济舱
其他舱位
```

---

### 11.8 厦门航空 MF

厦门航空页面有多张表：

- 厦航自身舱位表；
- 儿童旅客规则；
- 河北航空等其他规则。

注意：

- 不能解析所有表格；
- 必须锁定厦航自身目标表；
- 厦航页面使用“商务舱”而不是“公务舱”；
- 如需统一输出，应转换：

```text
商务舱 → 公务舱
```

如果没有识别“商务舱”，后续行会错误继承上一个“头等舱”。

另外，MF 必须使用：

```text
collector=html
```

误写为 `api` 会触发：

```text
JSONDecodeError
```

---

### 11.9 四川航空 3U

四川航空页面中的目标表由 JavaScript 动态生成，因此必须使用：

```text
collector=browser
```

真实结构：

```text
公务舱 rowspan=4
经济舱 rowspan=10
```

Parser 需要使用：

```python
current_cabin
```

让后续行继承舱室等级。

免票行：

```text
X/Z/O/I（免票）
```

不应作为正常舱室映射加入，否则 `I` 会出现冲突。

#### BrowserCollector 中曾出现的重要错误

错误写法：

```python
if "头等舱" | "经济舱" in text:
```

`|` 是按位或，不是逻辑或。

正确写法：

```python
if "头等舱" in text or "经济舱" in text:
```

该错误曾被：

```python
except Exception:
    continue
```

吞掉，导致所有 frame 被跳过，最终错误回退到主页面 HTML。

因此：

- 不要使用错误的 `|`；
- 不要让宽泛异常处理隐藏逻辑错误；
- frame 选择应使用精准关键词；
- 四川航空可用“舱位序列、基本累积率、定级航段”定位目标内容；
- 单测成功但 main 失败时，应比较 Collector 返回的 HTML，而不是先怀疑 BeautifulSoup。

---

### 11.10 春秋航空 9C

春秋航空为全经济舱布局。

当前 Parser：

1. 从页面正文定位“适用舱位”等区域；
2. 提取字母；
3. 带数字代码只保留字母；
4. 全部统一标记为经济舱；
5. 去重。

例如：

```text
R1、R2、R3、R4 → R
P1、P2、P3、P4、P5 → P
```

注意：

- 页面视觉上像表格，不代表源码一定使用 `<table>`；
- 不能只依赖 `soup.find_all("table")`；
- 必要时应直接解析页面文本；
- 不需要识别具体产品类别，只提取订座字母并标记经济舱。

---

## 12. 常见问题与排查方法

### 12.1 JSONDecodeError

报错：

```text
JSONDecodeError: Expecting value
```

常见原因：

- HTML 页面误配置为 `api`；
- API URL 写成展示页面 URL；
- 请求参数没有传入；
- 接口返回 HTML 登录页或错误页。

排查：

```python
print(response.url)
print(response.status_code)
print(response.headers.get("Content-Type"))
print(response.text[:500])
```

---

### 12.2 Parser 需要 JSON，但收到 str

例如：

```text
TypeError: 海南航空解析器需要JSON数据
```

检查：

- collector 是否为 `api`；
- URL 是否为真实 API；
- `ApiCollector` 是否返回 `response.json()`；
- `source.params` 是否传入。

---

### 12.3 PdfCollector 参数数量错误

API Collector 接受：

```python
fetch(url, params)
```

其他 Collector 通常只接受：

```python
fetch(url)
```

因此：

```python
if source.collector_name == "api":
    data = collector.fetch(source.source_url, source.params)
else:
    data = collector.fetch(source.source_url)
```

---

### 12.4 同一结果打印两遍

通常不是映射重复，而是：

- Parser 打印了一遍；
- `test_single_airline.py` 又打印了一遍。

推荐：

```text
Parser 只打印“解析完成，共 N 条”
测试脚本负责打印明细
```

---

### 12.5 表格只解析到第一个代码

常见原因：

```python
re.fullmatch(r"[A-Z]", text)
```

只能识别单字母。

对于：

```text
B,M,U
M/U
H、Q、V
```

应先统一分隔符：

```python
normalized = (
    text.replace("，", ",")
        .replace("、", ",")
        .replace("/", ",")
)
```

再拆分：

```python
codes = re.split(r"[,\s]+", normalized)
```

---

### 12.6 rowspan 导致舱室等级丢失

表格可能是：

```text
公务舱 | J
       | C
       | D
```

后续行没有重复“公务舱”。

应使用：

```python
current_cabin
```

保存当前舱室名称。

---

### 12.7 浏览器中有表格，requests 中没有

说明内容可能来自：

- JavaScript；
- iframe；
- AJAX；
- 隐藏 API；
- 页面动态组件。

处理方式：

- 改用 `BrowserCollector`；
- 或在开发者工具中寻找真实接口。

---

### 12.8 main 失败，但单航司测试成功

不要先认定 BeautifulSoup 失效。

应检查：

1. 两边读取的配置是否相同；
2. 配置是否重复；
3. Collector 返回的 HTML 长度是否相同；
4. HTML 是否包含目标关键词；
5. BrowserCollector 是否选择了错误 frame；
6. 是否有异常被 `except Exception` 吞掉；
7. 两边保存的原始 HTML 是否一致。

同一份字符串传给同一个 Parser，BeautifulSoup 的结果应一致。

---

### 12.9 Excel 无法保存

报错：

```text
PermissionError: [Errno 13] Permission denied: 'cabin_mapping.xlsx'
```

通常原因：

- Excel 正在打开文件；
- WPS 正在打开文件；
- 文件预览窗格占用；
- 其他 Python 进程占用。

处理方法：

- 关闭 Excel/WPS；
- 关闭预览；
- 结束占用进程；
- 重新运行。

也可在保存失败时自动使用带时间戳的新文件名。

---

### 12.10 Excel 被重复导出

错误写法：

```python
for item in all_mappings:
    exporter.export(all_mappings)
```

正确做法：

```python
exporter = ExcelExporter()
exporter.export(all_mappings)
```

只在全部航司处理完成后调用一次。

---

### 12.11 文件路径错误

推荐：

```python
BASE_DIR = Path(__file__).resolve().parent
config_file = BASE_DIR / "航司座位代码等级对照表.txt"
```

避免从不同工作目录运行时出现：

```text
FileNotFoundError
```



### 12.12 config 第六列导致解包错误

如果配置增加了 `params`：

```text
HU|海南航空|api|hnair|URL|carrier=HU&segtyp=D
```

以下写法会报错：

```python
airline_code, airline_name, collector_name, parser_name, source_url = parts
```

应改为：

```python
airline_code = parts[0]
airline_name = parts[1]
collector_name = parts[2]
parser_name = parts[3]
source_url = parts[4]
```

第六列再单独解析。

---

## 13. Debug 文件管理建议
如果需要调试文件，查看网络结构，可以使用如下代码于航司parser的```parser()```中：
```
        # 可以自行打开 以查看网页结构
        """
        with open("shandongair_text_debug.txt", "w", encoding="utf-8") as file:
            file.write(page_text)#page_text or text
        """
```
调试期间常见文件：

```text
browser_debug.html
xxx_debug.html
xxx_text_debug.txt
xxx_table_debug.txt
xxx_target_table_debug.html
```

建议：

- 调试完成后删除不需要的文件；
- 或统一放入 `debug/`；
- 不要在正式运行中持续生成大量文件；
- 使用开关控制：

```python
DEBUG = False
```

仅在 `DEBUG=True` 时保存。

注意不要在调试文件中长期保存：

- Cookie；
- Token；
- 用户信息；
- 敏感接口返回。

---

## 14. 代码设计建议

### 14.1 Parser 不应硬编码可自动提取的规则

如果页面中已经明确提供：

```text
公务舱 J/C/D
经济舱 Y/B/M
```

Parser 应从页面解析，而不是直接写：

```python
business_classes = [...]
economy_classes = [...]
```

只有在确实缺少公开完整映射的情况下，才使用人工维护，例如当前中国联合航空。

---

### 14.2 判断与标准化分开

推荐：

```python
_is_cabin_level()
```

负责判断文本是不是舱室名称。

```python
_normalize_cabin_level()
```

负责统一：

```text
商务舱 → 公务舱
其它舱位 → 其他舱位
```

---

### 14.3 提取组合代码应形成公共工具

多个航司都会出现：

```text
J/C/D
B,M,U
H、Q、V
```

后续可创建：

```text
utils/cabin_utils.py
```

统一处理：

- 英文逗号；
- 中文逗号；
- 顿号；
- 斜杠；
- 反斜杠；
- 空格；
- 带数字代码；
- 去重。

---

### 14.4 不要吞掉所有异常

不推荐：

```python
except Exception:
    continue
```

更合适：

```python
except Exception as error:
    print("读取 frame 失败:", frame.url, error)
    continue
```

---

### 14.5 动态页面等待条件应配置化

固定等待：

```python
page.wait_for_timeout(10000)
```

不够稳定。

后续可在配置中加入：

```yaml
wait_keywords:
  - 舱位序列
  - 基本累积率
```

BrowserCollector 根据关键词等待目标内容出现。

---

## 15. 后续改进方向

### 15.1 规则版本管理

可增加：

```text
effective_date
expire_date
version
collected_at
```

用于记录历史规则。

以后航司越来越多，最好不要只分“成功/失败”，而是增加状态：
```text
SUPPORTED       已稳定支持
EXPERIMENTAL    已接入但需要观察
MANUAL_RULE     人工维护规则
BROKEN          页面改版，暂不可用
TODO            尚未接入
```
可在```annoucement```中维护，例如：
```
| 航司 | 状态 | 最近验证日期 | 备注 |
|---|---|---|---|
| CA | SUPPORTED | 2026-07 | API |
| KN | MANUAL_RULE | 2026-07 | 缺少完整公开映射 |
```

---

### 15.2 公告监控

后续可增加：

```text
定期访问官网
   ↓
提取公告
   ↓
识别舱位规则变化
   ↓
生成差异
   ↓
通知维护人员
```

---

### 15.3 冲突处理

当同一航司同一字母出现多个分类时，可根据：

- 生效日期；
- 失效日期；
- 国内/国际；
- 付费/免票；
- 产品类型；
- 数据优先级；

决定最终结果。

---

### 15.4 配置迁移到 YAML

当前文本配置简单直观，但字段继续增加后，可迁移为：

```yaml
HU:
  airline_name: 海南航空
  collector: api
  parser: hnair
  url: https://...
  params:
    carrier: HU
    segtyp: D
```

---

### 15.5 离线单元测试

建议保存脱敏后的样本：

```text
tests/
├── fixtures/
│   ├── sichuanair.html
│   ├── hnair.json
│   └── juneyaoair.pdf
└── test_parsers.py
```

这样官网临时无法访问时，仍能测试 Parser。

---

## 16. 使用边界

本项目用于：

```text
差旅审核辅助
数据采集
舱位映射维护
规则校验
```

航空公司网站结构、接口和舱位定义可能发生变化。

因此：

- 应定期检查数据源；
- 关键审核应保留来源地址；
- 页面变化后应重新验证 Parser；
- 人工维护规则需要重点复核；
- 程序结果不能替代人工最终审核。

---

## 17. 当前项目状态

截至当前版本，项目已完成 12 家航空公司的数据采集与解析流程，并覆盖：

```text
静态 HTML
动态 Browser
iframe
JSON API
PDF
人工维护规则
```

项目已经具备继续扩展更多航司、接入定时监控和支持企业差旅审核系统的基础能力。
"""FastAPI Web API 服务 - 医保规则翻译系统"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os

from insurance_translator.rules.rule_parser import RuleParser, Rule
from insurance_translator.rules.rule_index import RuleIndex
from insurance_translator.llm.translator import create_translator, TranslationResult as LLMTranslationResult
from insurance_translator.validator.rule_validator import RuleValidator
from insurance_translator.validator.translation_cache import TranslationCache


# 初始化 FastAPI 应用
app = FastAPI(
    title="医保规则翻译系统 API",
    description="将医保审核规则翻译为医生能理解的操作建议",
    version="0.1.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量
_rules: List[Rule] = []
_index: Optional[RuleIndex] = None
_cache = TranslationCache()
_validator = RuleValidator()


def load_rules():
    """加载规则数据"""
    global _rules, _index
    try:
        _rules = RuleParser.load_rules('data/insurance_rules.yaml')
        _index = RuleIndex()
        _index.index_rules(_rules)
        print(f"Loaded {len(_rules)} rules")
    except FileNotFoundError:
        print("Warning: insurance_rules.yaml not found")
        _rules = []
        _index = RuleIndex()


@app.on_event("startup")
async def startup_event():
    """启动时加载规则"""
    load_rules()


# ============ Pydantic 模型 ============

class RuleResponse(BaseModel):
    """规则响应模型"""
    code: str
    name: str
    description: str
    department: str
    applicable_diagnosis: Optional[List[str]] = None
    applicable_procedures: Optional[List[str]] = None
    restricted_hospital_level: Optional[str] = None
    restricted_drug_category: Optional[str] = None
    max_days: Optional[int] = None
    remarks: Optional[str] = None


class SearchResponse(BaseModel):
    """搜索响应模型"""
    total: int
    results: List[RuleResponse]


class TranslationResponse(BaseModel):
    """翻译响应模型"""
    rule_code: str
    original_summary: str
    operation_advice: str
    what_if_explanation: str
    department: str
    language: str = "zh"


class BatchTranslateRequest(BaseModel):
    """批量翻译请求模型"""
    department: str


class BatchTranslateResponse(BaseModel):
    """批量翻译响应模型"""
    department: str
    total: int
    results: List[TranslationResponse]


class DepartmentsResponse(BaseModel):
    """科室列表响应模型"""
    departments: List[str]


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str
    rules_loaded: int


class FeedbackRequest(BaseModel):
    """评分反馈请求模型"""
    rule_code: str
    rule_name: str
    rating: int
    comment: Optional[str] = ""
    timestamp: str


# ============ API 端点 ============

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """健康检查端点"""
    return HealthResponse(
        status="ok",
        rules_loaded=len(_rules)
    )


@app.get("/api/departments", response_model=DepartmentsResponse)
async def get_departments():
    """获取所有科室列表"""
    departments = RuleParser.get_departments(_rules)
    return DepartmentsResponse(departments=departments)


@app.get("/api/rules/search", response_model=SearchResponse)
async def search_rules(
    q: str = Query("", description="搜索关键词"),
    department: Optional[str] = Query(None, description="按科室筛选")
):
    """搜索规则"""
    if not _index:
        raise HTTPException(status_code=500, detail="规则数据未加载")

    results = _index.search(q)

    if department:
        results = [r for r in results if r.department == department]

    return SearchResponse(
        total=len(results),
        results=[RuleResponse(**r.to_dict()) for r in results]
    )


@app.get("/api/rules/{rule_code}", response_model=RuleResponse)
async def get_rule(rule_code: str):
    """获取指定规则"""
    rule = RuleParser.get_rule_by_code(_rules, rule_code)
    if not rule:
        raise HTTPException(status_code=404, detail=f"规则 {rule_code} 未找到")

    return RuleResponse(**rule.to_dict())


@app.get("/api/rules/{rule_code}/translation", response_model=TranslationResponse)
async def translate_rule(
    rule_code: str,
    language: str = Query("zh", description="目标语言")
):
    """翻译指定规则"""
    # 查找规则
    rule = RuleParser.get_rule_by_code(_rules, rule_code)
    if not rule:
        raise HTTPException(status_code=404, detail=f"规则 {rule_code} 未找到")

    # 检查缓存（使用 language 作为缓存键的一部分）
    cached = _cache.get(rule_code, language)
    if cached:
        return TranslationResponse(**cached)

    # 执行翻译（传入 language 参数）
    translator = create_translator("mock")
    context = {"language": language}
    translation = translator.translate_rule(rule, context)

    # 写入缓存
    _cache.set(rule_code, language, translation.to_dict())

    return TranslationResponse(**translation.to_dict())


@app.post("/api/rules/batch-translate", response_model=BatchTranslateResponse)
async def batch_translate_rules(request: BatchTranslateRequest):
    """批量翻译科室规则"""
    dept_rules = RuleParser.filter_by_department(_rules, request.department)

    if not dept_rules:
        raise HTTPException(
            status_code=404,
            detail=f"科室 '{request.department}' 未找到或无规则"
        )

    translator = create_translator("mock")
    results = []

    for rule in dept_rules:
        # 检查缓存
        cached = _cache.get(rule.code, "zh")
        if cached:
            results.append(TranslationResponse(**cached))
        else:
            translation = translator.translate_rule(rule, {"language": "zh"})
            _cache.set(rule.code, "zh", translation.to_dict())
            results.append(TranslationResponse(**translation.to_dict()))

    return BatchTranslateResponse(
        department=request.department,
        total=len(results),
        results=results
    )


from fastapi.staticfiles import StaticFiles

# ============ 静态文件服务 ============

# 挂载 web/public 目录为静态文件服务
web_public_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'web', 'public')
if os.path.exists(web_public_path):
    app.mount("/static", StaticFiles(directory=web_public_path), name="static")


@app.get("/")
async def root():
    """根路径返回 index.html"""
    from fastapi.responses import FileResponse
    index_path = os.path.join(web_public_path, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Insurance Rule Translator API"}


@app.get("/{page}")
async def serve_html_pages(page: str):
    """服务 HTML 页面（rule.html, department.html 等）"""
    from fastapi.responses import FileResponse
    if page.endswith('.html'):
        page_path = os.path.join(web_public_path, page)
        if os.path.exists(page_path):
            return FileResponse(page_path)
    raise HTTPException(status_code=404, detail="页面未找到")


@app.post("/api/feedback", status_code=201)
async def submit_feedback(request: FeedbackRequest):
    """接收翻译质量评分反馈"""
    import json
    from datetime import datetime

    feedback_data = {
        "rule_code": request.rule_code,
        "rule_name": request.rule_name,
        "rating": request.rating,
        "comment": request.comment,
        "timestamp": request.timestamp
    }

    # 保存到 data/feedback.json
    feedback_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'feedback.json')

    # 读取现有数据或创建新列表
    feedbacks = []
    if os.path.exists(feedback_file):
        try:
            with open(feedback_file, 'r', encoding='utf-8') as f:
                feedbacks = json.load(f)
        except (json.JSONDecodeError, IOError):
            feedbacks = []

    feedbacks.insert(0, feedback_data)

    # 写入文件
    try:
        with open(feedback_file, 'w', encoding='utf-8') as f:
            json.dump(feedbacks, f, ensure_ascii=False, indent=2)
        return {"status": "ok", "message": "反馈已保存"}
    except IOError as e:
        raise HTTPException(status_code=500, detail=f"保存反馈失败: {str(e)}")


# ============ 启动入口 ============

def start_server(host: str = "0.0.0.0", port: int = 8000):
    """启动服务器"""
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start_server()
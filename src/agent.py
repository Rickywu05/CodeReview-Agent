"""
CodeReview Agent - AI-powered multi-agent code review system
基于 Claude claude-sonnet-4-20250514 的多 Agent 协作代码审查系统
"""

import anthropic
import json
import os
from typing import Optional
from dataclasses import dataclass, field

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
MODEL = "claude-sonnet-4-20250514"


# ─── Data Models ──────────────────────────────────────────────────────────────

@dataclass
class ReviewResult:
    agent: str
    findings: list[str] = field(default_factory=list)
    score: int = 0          # 0-100
    summary: str = ""
    suggestions: list[str] = field(default_factory=list)


@dataclass
class ReviewReport:
    file_path: str
    overall_score: int = 0
    results: list[ReviewResult] = field(default_factory=list)
    final_summary: str = ""
    auto_fixed: bool = False
    fixed_code: Optional[str] = None


# ─── Sub-Agents ────────────────────────────────────────────────────────────────

def run_security_agent(code: str, language: str) -> ReviewResult:
    """Agent 1: 安全漏洞扫描"""
    prompt = f"""你是一位资深安全工程师。请对以下 {language} 代码进行安全审查。

代码：
```{language}
{code}
```

请以 JSON 格式返回（不要有 markdown 代码块）：
{{
  "findings": ["发现的安全问题列表"],
  "score": 0到100的安全评分,
  "summary": "一句话总结",
  "suggestions": ["改进建议列表"]
}}"""

    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    data = json.loads(response.content[0].text)
    return ReviewResult(agent="SecurityAgent", **data)


def run_quality_agent(code: str, language: str) -> ReviewResult:
    """Agent 2: 代码质量分析"""
    prompt = f"""你是一位代码质量专家。请对以下 {language} 代码进行质量审查，关注可读性、可维护性、复杂度。

代码：
```{language}
{code}
```

请以 JSON 格式返回（不要有 markdown 代码块）：
{{
  "findings": ["发现的质量问题列表"],
  "score": 0到100的质量评分,
  "summary": "一句话总结",
  "suggestions": ["改进建议列表"]
}}"""

    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    data = json.loads(response.content[0].text)
    return ReviewResult(agent="QualityAgent", **data)


def run_performance_agent(code: str, language: str) -> ReviewResult:
    """Agent 3: 性能优化分析"""
    prompt = f"""你是一位性能优化专家。请对以下 {language} 代码进行性能审查，关注时间复杂度、内存使用、算法效率。

代码：
```{language}
{code}
```

请以 JSON 格式返回（不要有 markdown 代码块）：
{{
  "findings": ["发现的性能问题列表"],
  "score": 0到100的性能评分,
  "summary": "一句话总结",
  "suggestions": ["改进建议列表"]
}}"""

    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    data = json.loads(response.content[0].text)
    return ReviewResult(agent="PerformanceAgent", **data)


def run_orchestrator(code: str, results: list[ReviewResult], language: str) -> tuple[str, Optional[str]]:
    """Orchestrator: 汇总所有 Agent 结果，生成最终报告和修复方案"""
    results_text = "\n\n".join([
        f"[{r.agent}] 评分:{r.score} | {r.summary}\n问题:{r.findings}\n建议:{r.suggestions}"
        for r in results
    ])

    prompt = f"""你是首席代码审查 Orchestrator。以下是三个专业 Agent 对代码的分析结果：

{results_text}

原始代码：
```{language}
{code}
```

请：
1. 综合所有 Agent 的发现，给出最终评估
2. 如果代码问题较多（综合评分 < 75），提供修复后的完整代码

以 JSON 格式返回（不要有 markdown 代码块）：
{{
  "final_summary": "综合评估总结（2-3句话）",
  "should_fix": true或false,
  "fixed_code": "修复后的完整代码，如果should_fix为false则为null"
}}"""

    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    data = json.loads(response.content[0].text)
    return data["final_summary"], data.get("fixed_code")


# ─── Main Entry ────────────────────────────────────────────────────────────────

def review_code(code: str, language: str = "python", file_path: str = "unknown") -> ReviewReport:
    """
    多 Agent 并行代码审查主入口
    三个专业 Agent 独立分析，Orchestrator 汇总决策
    """
    print(f"\n🔍 开始审查: {file_path} ({language})")
    print("─" * 50)

    # 并行运行三个 Sub-Agent（这里串行模拟，可用 concurrent.futures 并行化）
    print("  [1/4] SecurityAgent   正在扫描安全漏洞...")
    security = run_security_agent(code, language)

    print("  [2/4] QualityAgent    正在分析代码质量...")
    quality = run_quality_agent(code, language)

    print("  [3/4] PerformanceAgent 正在检测性能问题...")
    performance = run_performance_agent(code, language)

    print("  [4/4] Orchestrator    正在汇总生成报告...")
    results = [security, quality, performance]
    summary, fixed_code = run_orchestrator(code, results, language)

    overall_score = int((security.score + quality.score + performance.score) / 3)

    report = ReviewReport(
        file_path=file_path,
        overall_score=overall_score,
        results=results,
        final_summary=summary,
        auto_fixed=fixed_code is not None,
        fixed_code=fixed_code,
    )

    _print_report(report)
    return report


def _print_report(report: ReviewReport):
    """格式化打印审查报告"""
    score_emoji = "🟢" if report.overall_score >= 80 else "🟡" if report.overall_score >= 60 else "🔴"

    print(f"\n{'═' * 50}")
    print(f"  代码审查报告 - {report.file_path}")
    print(f"{'═' * 50}")
    print(f"  综合评分: {score_emoji} {report.overall_score}/100")
    print()

    for r in report.results:
        agent_emoji = {"SecurityAgent": "🔒", "QualityAgent": "✨", "PerformanceAgent": "⚡"}.get(r.agent, "🤖")
        print(f"  {agent_emoji} {r.agent}: {r.score}/100 — {r.summary}")
        for f in r.findings[:3]:
            print(f"     ⚠ {f}")

    print(f"\n  📋 总结: {report.final_summary}")

    if report.auto_fixed:
        print(f"\n  🔧 已自动生成修复版本（见 fixed_code 字段）")

    print(f"{'═' * 50}\n")


# ─── Demo ──────────────────────────────────────────────────────────────────────

DEMO_CODE = '''
import sqlite3

def get_user(username, password):
    conn = sqlite3.connect("users.db")
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    result = conn.execute(query).fetchone()
    data = []
    for i in range(len(result)):
        data.append(result[i])
    return data

def process_list(items):
    result = []
    for i in range(len(items)):
        for j in range(len(items)):
            if items[i] == items[j] and i != j:
                result.append(items[i])
    return result
'''

if __name__ == "__main__":
    report = review_code(
        code=DEMO_CODE,
        language="python",
        file_path="demo/user_service.py"
    )

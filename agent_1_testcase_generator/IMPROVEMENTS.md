# Agentic QA - Improvement Roadmap

This document tracks potential improvements for the Agentic QA Test Case Generator, organized by category and effort level.

---

## 🏗️ Architecture & Code Quality

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 1 | **Fix import inconsistencies** - Root-level `graph/`, `nodes/`, `config/`, `schemas/` are thin wrappers re-exporting from `agent_1_testcase_generator/`; pick one structure and remove duplication | Low | High |
| 2 | **Resolve circular imports** - `workflow.py` imports from both `graph.state` and `.state` (lines 7 vs 1) | Low | High |
| 3 | **Centralize configuration** - Move `QUALITY_CRITERIA`, thresholds, patterns to `config/settings.py` | Low | Medium |
| 4 | **Add type hints** - Many functions lack return type annotations | Low | Medium |
| 5 | **Extract interfaces** - Define protocols for LLM, evaluator, checkpointer to enable swapping implementations | Medium | Medium |

---

## 🎯 Prompt Engineering

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 6 | **Move prompts to `prompts/prompts.py`** - Currently hardcoded in `analysis.py`, `generation.py` | Low | High |
| 7 | **Add few-shot examples** - Improve generation quality with exemplars | Low | High |
| 8 | **Parameterize prompts** - Support different domains (API, UI, mobile, backend) | Medium | Medium |
| 9 | **Version prompts** - Track prompt iterations for reproducibility | Medium | Low |

---

## 🧪 Test Case Generation

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 10 | **Support multiple test cases per run** - Currently generates one batch; add iteration for comprehensive suites | Medium | High |
| 11 | **Add test case types** - Positive, negative, boundary, security, performance, accessibility | Medium | High |
| 12 | **Generate test data variations** - Data-driven testing with multiple data sets per test case | Medium | Medium |
| 13 | **Support preconditions/postconditions** - Add setup/teardown steps | Low | Medium |
| 14 | **Add priority/severity fields** - Critical, high, medium, low classification | Low | Medium |

---

## 🔗 Traceability & Coverage

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 15 | **Support multiple requirement formats** - Gherkin, Jira, Azure DevOps, Confluence, Excel | High | High |
| 16 | **Bidirectional traceability** - Link test cases → requirements AND requirements → test cases | Medium | High |
| 17 | **Coverage reporting** - Generate HTML/Markdown coverage matrix | Medium | High |
| 18 | **Handle implicit criteria** - Detect criteria not explicitly numbered | Medium | Medium |

---

## 📊 Evaluation & Quality

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 19 | **Add more DeepEval metrics** - Hallucination, bias, toxicity, summarization | Low | Medium |
| 20 | **Custom evaluation rubrics** - Domain-specific quality criteria | Medium | Medium |
| 21 | **Comparative evaluation** - A/B test different prompt strategies | Medium | Low |
| 22 | **Quality trends** - Track quality scores over time per project | Medium | Low |

---

## 👥 Human Review UX

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 23 | **Web UI for review** - Replace CLI with browser-based review dashboard | High | High |
| 24 | **Inline editing** - Allow reviewers to modify test cases directly in UI | High | Medium |
| 25 | **Bulk approve/reject** - Handle multiple test cases at once | Medium | Medium |
| 26 | **Reviewer assignments** - Route to specific reviewers by domain | Medium | Low |
| 27 | **Audit trail** - Log all decisions with timestamps, reviewer, rationale | Low | High |

---

## 💾 Persistence & Integration

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 28 | **Replace MemorySaver** - Add PostgreSQL, SQLite, Redis checkpointers for durability | Medium | High |
| 29 | **Export formats** - Jira Xray, Zephyr, TestRail, qTest, CSV, Excel, Gherkin | Medium | High |
| 30 | **CI/CD integration** - GitHub Actions, GitLab CI, Jenkins plugins | Medium | Medium |
| 31 | **Version control** - Git-backed test case history with diffs | Medium | Medium |
| 32 | **Test management sync** - Bi-directional sync with TestRail, Xray, etc. | High | Medium |

---

## 🤖 Multi-Agent & Parallelism

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 33 | **Parallel generation** - Generate test cases for independent criteria concurrently | Medium | High |
| 34 | **Specialized agents** - Security agent, performance agent, accessibility agent | High | Medium |
| 35 | **Critic agent** - Dedicated agent to review and improve generated cases | High | Medium |
| 36 | **Requirement clarification agent** - Auto-detect ambiguities and ask questions | High | Low |

---

## 📈 Observability & Monitoring

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 37 | **Add LangSmith tracing** - Full workflow observability | Low | High |
| 38 | **Metrics dashboard** - Generation success rate, attempt counts, quality scores | Medium | Medium |
| 39 | **Cost tracking** - Token usage and cost per test case/project | Low | Medium |
| 40 | **Alerting** - Notify on repeated failures or quality degradation | Medium | Low |

---

## 🔒 Security & Compliance

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 41 | **PII redaction** - Sanitize requirement docs before sending to LLM | Medium | High |
| 42 | **Data residency** - Support local/on-premise models (Ollama, vLLM) | Medium | Medium |
| 43 | **Access control** - Role-based permissions for test case access | High | Medium |
| 44 | **Audit logging** - Immutable log of all workflow actions | Medium | High |

---

## 🛠️ Developer Experience

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 45 | **Add pre-commit hooks** - Black, Ruff, mypy, pytest | Low | High |
| 46 | **Create PyPI package** - Installable as `pip install agentic-qa` | Medium | Medium |
| 47 | **Add CLI commands** - `init`, `generate`, `evaluate`, `export`, `migrate` | Medium | Medium |
| 48 | **Documentation site** - Sphinx/MkDocs with examples | Medium | Medium |
| 49 | **Contribution guide** - CONTRIBUTING.md with development setup | Low | High |

---

## ✅ Testing

| # | Improvement | Effort | Priority |
|---|-------------|--------|----------|
| 50 | **Integration tests** - End-to-end with real LLM (optional, marked) | Medium | High |
| 51 | **Contract tests** - Verify schema compatibility across versions | Low | Medium |
| 52 | **Property-based tests** - Hypothesis for schema validation edge cases | Medium | Low |
| 53 | **Load tests** - Concurrent workflow execution stress testing | Medium | Low |

---

## 🎯 Quick Wins (1-2 days each)

- [ ] Fix imports and circular dependencies (#1, #2)
- [ ] Move prompts to `prompts/prompts.py` (#6)
- [ ] Add pre-commit hooks (#45)
- [ ] Add export formats (CSV, Excel, Gherkin) (#29)
- [ ] Add LangSmith tracing (#37)
- [ ] Add audit trail for review decisions (#27)
- [ ] Create CONTRIBUTING.md (#49)

---

## 🚀 Medium Efforts (1-2 weeks each)

- [ ] Centralize configuration (#3)
- [ ] Add test case types (positive/negative/boundary) (#11)
- [ ] Bidirectional traceability matrix (#16)
- [ ] Coverage reporting (HTML/Markdown) (#17)
- [ ] Replace MemorySaver with SQLite/PostgreSQL (#28)
- [ ] Parallel generation for independent criteria (#33)
- [ ] Cost tracking per project (#39)
- [ ] PII redaction (#41)
- [ ] Integration tests with real LLM (#50)

---

## 🏔️ Major Efforts (1+ months each)

- [ ] Multi-format requirement input (Gherkin, Jira, Azure DevOps) (#15)
- [ ] Web-based review dashboard (#23)
- [ ] Bi-directional test management sync (TestRail, Xray) (#32)
- [ ] Multi-agent system (specialized agents, critic agent) (#34, #35)
- [ ] Full observability dashboard (#38)
- [ ] PyPI package with CLI (#46, #47)
- [ ] Role-based access control (#43)

---

## 📋 How to Use This Roadmap

1. **Pick a category** aligned with your current goals
2. **Start with Quick Wins** to build momentum
3. **Create GitHub Issues** for each item with detailed acceptance criteria
4. **Track progress** by updating the checkboxes above
5. **Re-prioritize** quarterly based on user feedback and business needs

---

## 💡 Contributing

Found something missing? Open a PR adding to this list with:
- Clear title and description
- Effort estimate (Low/Medium/High)
- Priority (High/Medium/Low)
- Any dependencies on other items

---

*Last updated: 2026-11-30*
*Generated from codebase analysis*
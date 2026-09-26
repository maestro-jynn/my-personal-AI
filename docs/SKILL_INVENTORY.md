# Kho Skill — Personal AI (Kafka + DRWF)

Nơi ghi các bộ skill có trên máy + skill muốn dùng/xây cho dự án. Người dùng
thêm; agent lưu và tra khi cần.

---

## A. Skill đã có trên máy

### 1. Bộ built-in (Anthropic / Claude — KiroCrew tích hợp sẵn)
- **Vị trí:** `C:\Users\nxbac\.kiro\crew\skills\` (mỗi skill có `.builtin-skill-provenance`)
- **Gồm (một phần):** artifacts, computer-use, web-browse, web-verify, prepare-pr,
  babysit, image-authoring, five-whys, goal-conductor, llm-council, pptx-maker,
  frontend-design-workflow, `git-guardrails-claude-code` (mang tên Claude)...
- **Ghi chú:** đây là skill nền của KiroCrew, không phải do người dùng import.

### 2. Bộ Matt Pocock (import) — `mattpocock/skills`
- **Vị trí:** `C:\Users\nxbac\.kiro\crew\skills\imported\codex\`
- **Nguồn:** [github.com/mattpocock/skills](https://github.com/mattpocock/skills)
  (xác định qua skill `setup-matt-pocock-skills`, `ask-matt`, và tham chiếu
  `mattpocock/skills` trong `triage-labels.md`)
- **Gồm ~40 skill kỹ thuật:** grill-me / grilling / grill-with-docs, tdd, triage,
  wayfinder, code-review, codebase-design, domain-modeling, ubiquitous-language,
  to-spec, to-tickets, request-refactor-plan, implement, diagnosing-bugs,
  research, prototype, handoff, teach, writing-* (beats/fragments/shape), wizard...
- **Đáng dùng cho dự án này:** `to-spec` + `to-tickets` (biến hội thoại thành
  spec/ticket cho DRWF), `codebase-design` + `domain-modeling` (thiết kế module),
  `code-review`, `diagnosing-bugs`.

---

## B. Skill muốn dùng / xây cho dự án (người dùng thêm)

*(chưa có mục nào — thêm khi cần)*

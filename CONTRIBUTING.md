# 🛠️ Contributing to FlowSphere

Thank you for your interest in contributing to **FlowSphere: Enterprise Intelligent Traffic Operations Platform**!

---

## 🚀 How to Contribute

### 1. Development Environment Setup
Fork the repository and clone it locally:

```bash
git clone https://github.com/your-username/FlowSphere.git
cd FlowSphere
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Running Automated Tests
Before submitting a pull request, ensure all tests pass cleanly:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

### 3. Pull Request Guidelines
- Create a feature branch (`git checkout -b feature/amazing-feature`).
- Write clear commit messages following Conventional Commits format (`feat:`, `fix:`, `docs:`).
- Ensure existing API contracts, database schemas, and PySpark Lakehouse pipelines are unbroken.
- Open a Pull Request referencing the related GitHub issue.

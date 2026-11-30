

\# Code-Scope – Code Change and Impact Analyzer



\## Overview

Code-Scope is a Python-based web application that compares two versions of a software project. It identifies code changes, analyzes dependencies, finds potentially affected files, and suggests testing activities.



\## Features

\- Upload old and new project versions using ZIP files.

\- Identify added, deleted, modified, and unchanged files.

\- Display line-by-line code differences.

\- Analyze Python imports and dependencies.

\- Identify potentially affected files.

\- Detect Python syntax errors.

\- Generate testing recommendations.

\- Apply ZIP upload security checks.



\## Technology Stack

\- Python

\- Flask

\- HTML and CSS

\- Jinja2

\- Python Standard Libraries: pathlib, tempfile, zipfile, difflib, ast



\## Project Structure

```text

Code-Scope/

├── analyzer/

│   ├── dependency\_analyzer.py

│   ├── file\_comparator.py

│   ├── impact\_analyzer.py

│   └── test\_recommender.py

├── static/

├── templates/

│   ├── index.html

│   └── result.html

├── uploads/

├── app.py

├── requirements.txt

└── README.md

```



\## Installation



Clone the repository:



```bash

git clone https://github.com/Jigyasa-prep/Code-Scope.git

cd Code-Scope

```



Create and activate a virtual environment:



```bash

python -m venv .venv

```



Windows PowerShell:



```powershell

.venv\\Scripts\\Activate.ps1

```



Install dependencies:



```bash

python -m pip install -r requirements.txt

```



\## Run the Application



```bash

python app.py

```



Open this URL in your browser:



http://127.0.0.1:5000



\## How to Use

1\. Open the Code-Scope web application.

2\. Upload the ZIP file of the older project version.

3\. Upload the ZIP file of the newer project version.

4\. Submit both files for analysis.

5\. Review the changed files, dependencies, affected files, syntax errors, and testing recommendations.



\## Security Measures

\- Maximum upload size: 50 MB.

\- Maximum ZIP archive members: 10,000.

\- Maximum total uncompressed size: 200 MB.

\- Password-protected ZIP files are rejected.

\- ZIP extraction paths are validated to prevent path traversal.



\## Limitations

\- The current implementation focuses on Python source-code analysis.

\- Dependency analysis is based on static import statements.

\- Dynamic imports and runtime behavior may not be detected.

\- Testing recommendations are suggestions; the application does not automatically execute the project's test suite.

\- The application is an academic prototype and requires production-level deployment security before public use.



\## Future Enhancements

\- Support for additional programming languages.

\- Improved dependency resolution.

\- Automated test execution.

\- Downloadable analysis reports.

\- Dependency visualization.



\## Repository

https://github.com/Jigyasa-prep/Code-Scope




## Running Automated Tests

Run the following command from the project root:

```bash
python -m unittest discover -s tests -v
```


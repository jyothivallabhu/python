

## Setup

1. **Create and activate virtual environment:**
   ```bash
   python -m venv myenv
   myenv\Scripts\activate.ps1  # Windows PowerShell
   ```

2. **Install dependencies:**
   ```bash
   pip install fastapi uvicorn
    pip install fastapi uvicorn sqlalchemy databases mysql-connector-python
	pip install python-jose passlib
   ```

3. **Run the application:**
   ```bash
   uvicorn main:app --reload
   ```


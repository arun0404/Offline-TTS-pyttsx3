**IMPORTANT**

Run powershell as administrator. Then run this script
```bash
    Get-ChildItem "HKLM:\SOFTWARE\Microsoft\Speech_OneCore\Voices\Tokens" | Where-Object { $_.Name -match "Heera|Ravi" } | ForEach-Object { Copy-Item $_.PSPath -Destination "HKLM:\SOFTWARE\Microsoft\Speech\Voices\Tokens" -Recurse }
```

1.  **Create a fresh Virtual Environment:**
    ```bash
    python -m venv venv
    ```
2.  **Activate it:**
    ```bash
    .\venv\Scripts\activate
    ```
3.  **The "Pre-Install" (Crucial):**
    First, install the tools that handle the packages:
    ```bash
    pip install --no-index --find-links=./packages wheel setuptools
    ```
4.  **The Main Install:**
    Now, install your libraries. Pip will look inside your folder instead of trying to hit the web:
    ```bash
    pip install --no-index --find-links=./packages -r requirements.txt
    ```
5. **Run The Code**
    ```bash
    uvicorn main:app --reload
    ```
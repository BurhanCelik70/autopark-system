"""Web sitesini başlatır.

    pip install -r requirements.txt
    python app.py            -> http://127.0.0.1:5000  (admin / otopark123)
"""
from web import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)

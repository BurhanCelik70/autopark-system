"""Sayfa ve API rotaları. Her dosyanın sorumlusu dosyanın başında yazıyor."""
from __future__ import annotations

from functools import wraps

from flask import current_app, jsonify, redirect, request, session, url_for

from ..servis import OtoparkServisi


def servis() -> OtoparkServisi:
    return current_app.extensions["servis"]


def giris_gerekli(f):
    """Yönetici girişi yapılmadıysa sayfaları giriş ekranına, API'yi 401'e yönlendirir."""
    @wraps(f)
    def sarmal(*args, **kwargs):
        if not session.get("yonetici"):
            if request.path.startswith("/api/"):
                return jsonify(hata="Giriş yapmalısınız"), 401
            return redirect(url_for("auth.giris_yap", sonraki=request.path))
        return f(*args, **kwargs)
    return sarmal


def json_govde() -> dict:
    return request.get_json(silent=True) or {}

# /frontend/app.py

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import os
import requests
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Obtén la URL del API Gateway desde las variables de entorno.
# Esta variable debe estar configurada en el docker-compose.yml.
API_GATEWAY_URL = os.getenv("API_GATEWAY_URL", "http://localhost:8000")

@app.route("/")
def index():
    """Ruta de la página de inicio."""
    return render_template("index.html", title="Inicio")

@app.route("/login", methods=["GET", "POST"])
def login():
    """Ruta para iniciar sesión."""
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        
        try:
            # Buscar usuario por email
            response = requests.get(f"{API_GATEWAY_URL}/api/v1/auth/users/{email.split('@')[0]}")
            if response.status_code == 200:
                user_data = response.json()
                # En producción, aquí deberías verificar la contraseña hash
                session['user_id'] = user_data.get('username')
                session['user_email'] = user_data.get('email')
                session['user_name'] = user_data.get('full_name')
                session['is_medical'] = user_data.get('is_medical_professional', False)
                flash('Inicio de sesión exitoso', 'low')
                return redirect(url_for('dashboard'))
            else:
                flash('Email o contraseña incorrectos', 'high')
        except requests.exceptions.RequestException as e:
            print(f"Error al iniciar sesión: {e}")
            flash('Error de conexión. Intenta más tarde.', 'high')
    
    return render_template("login.html", title="Iniciar Sesión")

@app.route("/register", methods=["GET", "POST"])
def register():
    """Ruta para registrar nuevo usuario."""
    if request.method == "POST":
        user_data = {
            "username": request.form.get("username"),
            "email": request.form.get("email"),
            "password": request.form.get("password"),
            "full_name": request.form.get("full_name"),
            "is_medical_professional": request.form.get("user_type") == "true"
        }
        
        try:
            response = requests.post(f"{API_GATEWAY_URL}/api/v1/auth/users", json=user_data)
            if response.status_code == 200:
                created_user = response.json()
                session['user_id'] = created_user.get('username')
                session['user_email'] = created_user.get('email')
                session['user_name'] = created_user.get('full_name')
                session['is_medical'] = created_user.get('is_medical_professional', False)
                flash('Registro exitoso. ¡Bienvenido!', 'low')
                return redirect(url_for('dashboard'))
            else:
                flash('Error en el registro. El usuario ya puede existir.', 'high')
        except requests.exceptions.RequestException as e:
            print(f"Error al registrar: {e}")
            flash('Error de conexión. Intenta más tarde.', 'high')
    
    return render_template("registro.html", title="Registro")

@app.route("/logout")
def logout():
    """Cerrar sesión."""
    session.clear()
    flash('Has cerrado sesión correctamente', 'low')
    return redirect(url_for('index'))

@app.route("/dashboard")
def dashboard():
    """Dashboard principal."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    metrics = []
    analysis = None
    alerts = []
    
    try:
        # Obtener métricas
        response = requests.get(f"{API_GATEWAY_URL}/api/v1/metrics/api/v1/metrics/")
        if response.status_code == 200:
            metrics = response.json()
    except:
        pass
    
    try:
        # Obtener análisis
        response = requests.get(f"{API_GATEWAY_URL}/api/v1/analisis/api/v1/analysis/")
        if response.status_code == 200:
            analysis_data = response.json()
            if analysis_data:
                analysis = analysis_data[0]
    except:
        pass
    
    try:
        # Obtener alertas
        response = requests.get(f"{API_GATEWAY_URL}/api/v1/alerts/api/v1/alerts/")
        if response.status_code == 200:
            alerts = response.json()
    except:
        pass
    
    user = {
        'username': session.get('user_id'),
        'email': session.get('user_email'),
        'full_name': session.get('user_name')
    }
    
    return render_template("dashboard.html", title="Dashboard", 
                         user=user, metrics=metrics, analysis=analysis, alerts=alerts)

@app.route("/new-item", methods=["GET", "POST"])
def new_item():
    """Ruta para crear una nueva métrica de salud."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == "POST":
        metric_data = {
            "systolic_pressure": int(request.form.get("systolic_pressure")),
            "diastolic_pressure": int(request.form.get("diastolic_pressure")),
            "heart_rate": int(request.form.get("heart_rate", 0)) or None,
            "weight": float(request.form.get("weight", 0)) or None
        }
        
        try:
            response = requests.post(f"{API_GATEWAY_URL}/api/v1/metrics/api/v1/metrics/", json=metric_data)
            if response.status_code == 200:
                # Generar análisis automáticamente
                requests.post(f"{API_GATEWAY_URL}/api/v1/analisis/api/v1/analysis/generate")
                
                # Generar alerta si la presión está alta
                if metric_data["systolic_pressure"] > 140 or metric_data["diastolic_pressure"] > 90:
                    alert_data = {
                        "title": "Presión Arterial Elevada",
                        "message": f"Tu presión arterial ({metric_data['systolic_pressure']}/{metric_data['diastolic_pressure']}) está por encima del rango normal",
                        "priority": "high"
                    }
                    requests.post(f"{API_GATEWAY_URL}/api/v1/alerts/api/v1/alerts/", json=alert_data)
                
                flash('Métricas registradas exitosamente', 'low')
                return redirect(url_for('dashboard'))
            else:
                flash('Error al registrar las métricas', 'high')
        except requests.exceptions.RequestException as e:
            print(f"Error al crear métrica: {e}")
            flash('Error de conexión. Intenta más tarde.', 'high')
    
    return render_template("new_item.html", title="Agregar Métricas")

@app.route("/graficas")
def graficas():
    """Ruta para mostrar gráficas."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    metrics = []
    try:
        response = requests.get(f"{API_GATEWAY_URL}/api/v1/metrics/api/v1/metrics/")
        if response.status_code == 200:
            metrics = response.json()
    except:
        pass
    
    return render_template("graficas.html", title="Gráficas", metrics=metrics)

@app.route("/alerts")
def alerts():
    """Ruta para mostrar alertas."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    alerts = []
    try:
        response = requests.get(f"{API_GATEWAY_URL}/api/v1/alerts/api/v1/alerts/")
        if response.status_code == 200:
            alerts = response.json()
    except:
        pass
    
    return render_template("alerts.html", title="Alertas", alerts=alerts)

@app.route("/api/simulate-alert", methods=["POST"])
def simulate_alert():
    """API para simular envío de alerta."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'No autorizado'}), 401
    
    alert_data = request.get_json()
    
    try:
        response = requests.post(f"{API_GATEWAY_URL}/api/v1/alerts/api/v1/alerts/", json=alert_data)
        if response.status_code == 200:
            return jsonify({'success': True, 'message': 'Alerta creada'})
        else:
            return jsonify({'success': False, 'message': 'Error al crear alerta'})
    except:
        return jsonify({'success': False, 'message': 'Error de conexión'})

@app.route("/api/alerts/<alert_id>/read", methods=["PUT"])
def mark_alert_read(alert_id):
    """API para marcar alerta como leída."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'No autorizado'}), 401
    
    try:
        response = requests.put(f"{API_GATEWAY_URL}/api/v1/alerts/api/v1/alerts/{alert_id}/read")
        if response.status_code == 200:
            return jsonify({'success': True, 'message': 'Alerta marcada como leída'})
        else:
            return jsonify({'success': False, 'message': 'Error al marcar alerta'})
    except:
        return jsonify({'success': False, 'message': 'Error de conexión'})

# Rutas adicionales para compatibilidad
@app.route("/medico")
def medico():
    """Ruta de compatibilidad que redirige al dashboard si está logueado."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route("/sesion")
def sesion():
    """Ruta de compatibilidad que redirige al login."""
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


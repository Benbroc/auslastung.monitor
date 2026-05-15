from flask import Flask, render_template, jsonify
import psutil

app = Flask(__name__)

# Anzahl der CPU-Kerne für die korrekte Prozentrechnung
CPU_CORES = psutil.cpu_count()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/stats')
def stats():
    # interval=0.1 sorgt für eine kurze Messung, damit nicht 0% erscheint
    return jsonify({
        'cpu_usage': psutil.cpu_percent(interval=0.1),
        'ram_usage': psutil.virtual_memory().percent,
        'disk_usage': psutil.disk_usage('/').percent
    })

@app.route('/processes/<sort_by>')
def processes(sort_by):
    procs = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            p_info = proc.info
            
            # FIX: System Idle Process (ID 0) ignorieren, da er > 1000% anzeigt
            if p_info['pid'] == 0 or p_info['name'] == 'System Idle Process':
                continue
            
            # CPU-Wert durch Kerne teilen, um max. 100% zu erhalten
            raw_cpu = p_info['cpu_percent'] if p_info['cpu_percent'] else 0.0
            p_info['cpu_percent'] = round(raw_cpu / CPU_CORES, 1)
            
            # RAM auf eine Nachkommastelle runden
            p_info['memory_percent'] = round(p_info['memory_percent'], 1)
            
            # PID sicher als Ganzzahl
            p_info['pid'] = int(p_info['pid'])
            
            procs.append(p_info)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    
    # Sortieren nach gewählter Spalte
    sort_key = 'cpu_percent' if sort_by == 'cpu' else 'memory_percent'
    top_procs = sorted(procs, key=lambda x: x[sort_key], reverse=True)[:10]
    
    return jsonify(top_procs)

if __name__ == '__main__':
    # host='0.0.0.0' macht die Seite im ganzen Netzwerk erreichbar
    # port=5000 ist der Standard-Port
    app.run(host='0.0.0.0', port=5000, debug=False)
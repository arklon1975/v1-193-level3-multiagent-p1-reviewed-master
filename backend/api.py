from flask import Flask, abort, request, jsonify
from uuid import uuid4
from threading import Thread
import time
from crews import TechnologyResearchCrew
from log_manager import append_event, outputs, outputs_lock, Event
import json

app = Flask(__name__)

#def kickoff_crew(input_id, technologies: list[str], businessareas):
   # Simulamos el proceso largo de los agentes
    #print(f"--- [START] Proceso iniciado para ID: {input_id} ---")
    #time.sleep(10) # Simulación de trabajo pesado
    #print(f"--- [END] Proceso completado para ID: {input_id} ---")

def kickoff_crew(input_id, technologies: list[str], businessareas: list[str]):
    print(f"Running crew for {input_id} with technologies {technologies} and businessareas {businessareas}")

    results = None
    try:
        technology_research_crew = TechnologyResearchCrew(input_id)
        technology_research_crew.setup_crew(
            technologies, businessareas)
        results = technology_research_crew.kickoff()

    except Exception as e:
        print(f"CREW FAILED: {str(e)}")
        append_event(input_id, f"CREW FAILED: {str(e)}")
        with outputs_lock:
            outputs[input_id].status = 'ERROR'
            outputs[input_id].result = str(e)

    with outputs_lock:
        outputs[input_id].status = 'COMPLETE'
        outputs[input_id].result = results
        outputs[input_id].events.append(
            Event(timestamp=datetime.now(), data="Crew complete"))

    # TODO: SETUP THE CREW HERE
    # TODO: RUN THE CREW HERE
    # TODO: LET APP KNOW WE ARE DONE (e.g., update a database or a global dict)

@app.route('/api/multiagent', methods=['POST'])
def multiagent():
    data = request.json
    
    # 1. Validación (Si falla, el código se para aquí)
    if not data or 'technologies' not in data or 'businessareas' not in data:
        abort(400, description="Invalid request with missing data.")

    # 2. Creación de ID y extracción de datos (FUERA del if anterior)
    input_id = str(uuid4())
    technologies = data['technologies']
    businessareas = data['businessareas']

    # 3. Lanzar el proceso en SEGUNDO PLANO (Thread)
    # Esto permite responder al usuario inmediatamente sin esperar a los agentes
    thread = Thread(target=kickoff_crew, args=(input_id, technologies, businessareas))
    thread.start()
    
    # 4. Devolvemos el ID al usuario para que pueda consultar el estado después
    return jsonify({
        "status": "proceso_iniciado",
        "input_id": input_id,
        "message": "Los agentes están trabajando, usa el input_id para consultar el estado."
    }), 202 # 202 significa "Accepted" (Aceptado para procesamiento)

# @app.route('/api/multiagent/<input_id>', methods=['GET'])
# def get_status(input_id):
#     return jsonify({
#         "input_id": input_id,
#         "status": f"El proceso {input_id} está en curso o finalizado (aquí deberías consultar una base de datos o dict global)"
#     }), 200

@app.route('/api/multiagent/<input_id>', methods=['GET'])
def get_status(input_id):
    with outputs_lock:
        output = outputs.get(input_id)
        if output is None:
            abort(404, description="Output not found")

     # Parse the output.result string into a JSON object
    try:
        result_json = json.loads(output.result)
    except json.JSONDecodeError:
        # If parsing fails, set result_json to the original output.result string
        result_json = output.result

    return jsonify({
        "input_id": input_id,
        "status": output.status,
        "result": result_json,
        "events": [{"timestamp": event.timestamp.isoformat(), "data": event.data} for event in output.events]
    })

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=3001, debug=True)

    





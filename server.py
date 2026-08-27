import json
from wsgiref.simple_server import make_server 

# Base de datos en memoria (diccionario / HashMap)
tasks_db = {}
next_id = 1


def enviar_respuesta_json(start_response, codigo_estado, datos):
    # (INICIO DE LA FUNCIÓN: enviar_respuesta_json)

    cuerpo = (json.dumps(datos)).encode("utf-8")

    headers = [ ("Content-Type", "application/json"),("Content-Length", str(len(cuerpo))),]

    start_response(codigo_estado, headers)
    return [cuerpo]

    # (FIN DE LA FUNCIÓN: enviar_respuesta_json)


def app(environ, start_response):
    # (INICIO DE LA FUNCIÓN: app)

    global next_id

    metodo = environ.get("REQUEST_METHOD", "")
    ruta = environ.get("PATH_INFO", "")
    partes_ruta = ruta.split("/")

    # 1. GET /tasks -> Ver todas las tareas
    if (metodo == "GET") and (ruta == "/tasks"):
        # (INICIO DEL BLOQUE: GET /tasks)
        lista_de_tareas = list(tasks_db.values())
        return enviar_respuesta_json(start_response, "200 OK", lista_de_tareas)
        # (FIN DEL BLOQUE: GET /tasks)

    # 2. GET /tasks/{id} -> Ver una tarea por ID
    if ((metodo == "GET") and (len(partes_ruta) == 3) and (partes_ruta[1] == "tasks")):
        # (INICIO DEL BLOQUE: GET /tasks/{id})
        if (partes_ruta[2].isdigit()) == True:
            # (INICIO: Validar que el ID es un numero)
            id_tarea = int(partes_ruta[2])

            if (id_tarea in tasks_db) == True:
                # (INICIO: Tarea existe)
                return enviar_respuesta_json(start_response, "200 OK", tasks_db[id_tarea])
                # (FIN: Tarea existe)
            else:
                # (INICIO: Tarea no existe)
                return enviar_respuesta_json(start_response,"404 Not Found",{"error": "Tarea no encontrada"},)
                # (FIN: Tarea no existe)
            # (FIN: Validar que el ID es un numero)
        # (FIN DEL BLOQUE: GET /tasks/{id})

    # 3. POST /tasks -> Crear una nueva tarea
    if (metodo == "POST") and (ruta == "/tasks"):
        # (INICIO DEL BLOQUE: POST /tasks)
        tamanio_cuerpo = int(environ.get("CONTENT_LENGTH", 0))
        texto_recibido = environ["wsgi.input"].read(tamanio_cuerpo)
        datos_recibidos = json.loads(texto_recibido)

        nueva_tarea = {"id": next_id}
        nueva_tarea.update(datos_recibidos)

        tasks_db[next_id] = nueva_tarea
        next_id = next_id + 1

        return enviar_respuesta_json(start_response, "201 Created", nueva_tarea)
        # (FIN DEL BLOQUE: POST /tasks)

    # 4. PATCH /tasks/{id} -> Modificar parcialmente una tarea
    if ((metodo == "PATCH")
        and (len(partes_ruta) == 3)
        and (partes_ruta[1] == "tasks")):
        # (INICIO DEL BLOQUE: PATCH /tasks/{id})
        if (partes_ruta[2].isdigit()) == True:
            # (INICIO: Validar ID)
            id_tarea = int(partes_ruta[2])

            if (id_tarea in tasks_db) == True:
                # (INICIO: Si la tarea existe)
                tamanio_cuerpo = int(environ.get("CONTENT_LENGTH", 0))
                texto_recibido = environ["wsgi.input"].read(tamanio_cuerpo)
                cambios = json.loads(texto_recibido)

                tasks_db[id_tarea].update(cambios)

                return enviar_respuesta_json(start_response, "200 OK", tasks_db[id_tarea])
                # (FIN: Si la tarea existe)
            else:
                # (INICIO: Si la tarea no existe)
                return enviar_respuesta_json(start_response,"404 Not Found",{"error": "Tarea no encontrada"},)
                # (FIN: Si la tarea no existe)
            # (FIN: Validar ID)
        # (FIN DEL BLOQUE: PATCH /tasks/{id})

    # 5. DELETE /tasks/{id} -> Borrar una tarea
    if ((metodo == "DELETE")and (len(partes_ruta) == 3)and (partes_ruta[1] == "tasks")):
        # (INICIO DEL BLOQUE: DELETE /tasks/{id})
        if (partes_ruta[2].isdigit()) == True:
            # (INICIO: Validar ID)
            id_tarea = int(partes_ruta[2])

            if (id_tarea in tasks_db) == True:
                # (INICIO: Borrar tarea)
                tarea_borrada = tasks_db.pop(id_tarea)
                return enviar_respuesta_json(start_response, "200 OK", tarea_borrada)
                # (FIN: Borrar tarea)
            else:
                # (INICIO: Tarea no encontrada)
                return enviar_respuesta_json(start_response,"404 Not Found",{"error": "Tarea no encontrada"},)
                # (FIN: Tarea no encontrada)
            # (FIN: Validar ID)
        # (FIN DEL BLOQUE: DELETE /tasks/{id})

    # Respuesta por defecto si no coincide ninguna ruta
    return enviar_respuesta_json( start_response,"404 Not Found", {"error": "Ruta o metodo no encontrado"},)

    # (FIN DE LA FUNCIÓN: app)


# Iniciar el servidor
if __name__ == "__main__":
    puerto = 9292
    print(f"Servidor corriendo en http://localhost:{puerto}")
    servidor = make_server("localhost", puerto, app)
    servidor.serve_forever()
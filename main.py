from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()

# Archivos estáticos e imágenes
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Base de datos en memoria
ciudades = {
    "cartagena": {
        "nombre": "Cartagena",
        "descripcion": "Cartagena es una ciudad portuaria en la costa caribeña de Colombia.",
        "imagen": "/static/img/cartagena_castillo.jpg",
        "lugares": [
            {
                "nombre": "Castillo de San Felipe",
                "direccion": "Calle 32 #17-85, Cartagena",
                "descripcion": "Una fortaleza militar construida en el siglo XVII.",
                "imagen": "/static/img/cartagena_castillo.jpg"
            }
        ]
    },
    "bogota": {
        "nombre": "Bogotá",
        "descripcion": "Bogotá es una metrópolis multicultural, capital de Colombia y la ciudad más grande del país.",
        "imagen": "/static/img/bogota_monserrate.jpg",
        "lugares": [
            {
                "nombre": "Monserrate",
                "direccion": "Cerro de Monserrate, Bogotá",
                "descripcion": "Un mirador icónico de la ciudad con iglesia y restaurantes.",
                "imagen": "/static/img/bogota_monserrate.jpg"
            }
        ]
    },
    "medellin": {
        "nombre": "Medellín",
        "descripcion": "Medellín es conocida como la ciudad de la eterna primavera.",
        "imagen": "/static/img/medellin_comuna13.jpg",
        "lugares": [
            {
                "nombre": "Comuna 13",
                "direccion": "San Javier, Medellín",
                "descripcion": "Barrio famoso por su transformación social y cultural.",
                "imagen": "/static/img/medellin_comuna13.jpg"
            }
        ]
    },
    "santamarta": {
        "nombre": "Santa Marta",
        "descripcion": "Santa Marta es la ciudad más antigua de Colombia y puerta al Parque Tayrona.",
        "imagen": "/static/img/parque_tayrona.jpg",
        "lugares": [
            {
                "nombre": "Parque Tayrona",
                "direccion": "Carretera Santa Marta - Riohacha",
                "descripcion": "Un parque natural con playas y montañas.",
                "imagen": "/static/img/parque_tayrona.jpg"
            }
        ]
    },
    "sanandres": {
        "nombre": "San Andrés",
        "descripcion": "San Andrés es una isla en el Caribe con playas paradisíacas.",
        "imagen": "/static/img/san_andres_playa.jpg",
        "lugares": [
            {
                "nombre": "Playa Spratt Bight",
                "direccion": "San Andrés, Colombia",
                "descripcion": "Playa principal de arena blanca y mar de siete colores.",
                "imagen": "/static/img/san_andres_playa.jpg"
            }
        ]
    }
}


# --- Página principal ---
@app.get("/", response_class=HTMLResponse)
async def home(request: Request, buscar: str = None):
    ciudades_filtradas = ciudades
    if buscar:
        ciudades_filtradas = {
            k: v for k, v in ciudades.items() if buscar.lower() in v["nombre"].lower()
        }
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "ciudades": ciudades_filtradas}
    )


# --- Página de detalle de una ciudad ---
@app.get("/ciudad/{nombre}", response_class=HTMLResponse)
async def ciudad_detalle(request: Request, nombre: str):
    ciudad = ciudades.get(nombre.lower())
    if not ciudad:
        return HTMLResponse(content="Ciudad no encontrada", status_code=404)
    return templates.TemplateResponse(
        "ciudad.html",
        {"request": request, "ciudad": ciudad, "nombre": nombre}
    )


# --- Crear ciudad ---
@app.get("/crear", response_class=HTMLResponse)
async def crear_form(request: Request):
    return templates.TemplateResponse("crear.html", {"request": request})


@app.post("/crear")
async def crear_ciudad(
    nombre: str = Form(...),
    descripcion: str = Form(...),
    imagen: str = Form(...)
):
    if nombre.lower() in ciudades:
        return HTMLResponse(content="La ciudad ya existe", status_code=400)

    # Permitir URL externas o imágenes locales en /static/img/
    if not (imagen.startswith("http://") or imagen.startswith("https://") or imagen.startswith("/static/")):
        imagen = f"/static/img/{imagen}"

    ciudades[nombre.lower()] = {
        "nombre": nombre,
        "descripcion": descripcion,
        "imagen": imagen,
        "lugares": []
    }
    return RedirectResponse(url=f"/ciudad/{nombre.lower()}", status_code=303)


# --- Crear lugar en una ciudad ---
@app.get("/crear_lugar/{ciudad}", response_class=HTMLResponse)
async def crear_lugar_form(request: Request, ciudad: str):
    return templates.TemplateResponse(
        "crear_lugar.html",
        {"request": request, "ciudad": ciudad}
    )


@app.post("/crear_lugar/{ciudad}")
async def crear_lugar(
    ciudad: str,
    nombre: str = Form(...),
    direccion: str = Form(...),
    descripcion: str = Form(...),
    imagen: str = Form(...)
):
    if ciudad.lower() in ciudades:
        if not (imagen.startswith("http://") or imagen.startswith("https://") or imagen.startswith("/static/")):
            imagen = f"/static/img/{imagen}"

        ciudades[ciudad.lower()]["lugares"].append(
            {
                "nombre": nombre,
                "direccion": direccion,
                "descripcion": descripcion,
                "imagen": imagen
            }
        )
        return RedirectResponse(url=f"/ciudad/{ciudad.lower()}", status_code=303)
    return HTMLResponse(content="Ciudad no encontrada", status_code=404)


# --- Editar lugar ---
@app.get("/editar/{ciudad}/{id}", response_class=HTMLResponse)
async def editar_form(request: Request, ciudad: str, id: int):
    if ciudad.lower() not in ciudades or id >= len(ciudades[ciudad.lower()]["lugares"]):
        return HTMLResponse(content="Lugar no encontrado", status_code=404)
    
    lugar = ciudades[ciudad.lower()]["lugares"][id]
    return templates.TemplateResponse(
        "editar.html",
        {"request": request, "ciudad": ciudad, "id": id, "lugar": lugar}
    )


@app.post("/editar/{ciudad}/{id}")
async def editar_lugar(
    ciudad: str,
    id: int,
    nombre: str = Form(...),
    direccion: str = Form(...),
    descripcion: str = Form(...),
    imagen: str = Form(...)
):
    if ciudad.lower() in ciudades and id < len(ciudades[ciudad.lower()]["lugares"]):
        if not (imagen.startswith("http://") or imagen.startswith("https://") or imagen.startswith("/static/")):
            imagen = f"/static/img/{imagen}"

        ciudades[ciudad.lower()]["lugares"][id] = {
            "nombre": nombre,
            "direccion": direccion,
            "descripcion": descripcion,
            "imagen": imagen
        }
        return RedirectResponse(url=f"/ciudad/{ciudad.lower()}", status_code=303)
    
    return HTMLResponse(content="Lugar no encontrado", status_code=404)
@app.post("/eliminar_ciudad/{nombre}")
async def eliminar_ciudad(nombre: str, request: Request):
    if nombre.lower() in ciudades:
        del ciudades[nombre.lower()]
        return RedirectResponse(url="/", status_code=303)
    return HTMLResponse(content="Ciudad no encontrada", status_code=404)
@app.post("/eliminar_lugar/{ciudad}/{lugar}")
async def eliminar_lugar(ciudad: str, lugar: str):
    if ciudad.lower() in ciudades:
        lugares = ciudades[ciudad.lower()]["lugares"]
        ciudades[ciudad.lower()]["lugares"] = [
            l for l in lugares if l["nombre"].lower() != lugar.lower()
        ]
        return RedirectResponse(url=f"/ciudad/{ciudad}", status_code=303)
    return HTMLResponse(content="Lugar no encontrado", status_code=404)
# --- Página principal con búsqueda ---
@app.get("/buscar", response_class=HTMLResponse)
def buscar(request: Request, q: str = None):
    resultados = {}
    if q:
        for clave, ciudad in ciudades.items():
            if q.lower() in ciudad["nombre"].lower():
                resultados[clave] = ciudad

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "ciudades": resultados,
            "buscar": q,
            "sin_resultados": (q and not resultados)  # 👈 Bandera si no encuentra nada
        }
    )

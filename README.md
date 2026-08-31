# Padel API

API REST en FastAPI para puntuar pistas y clubes de pádel.

## Arranque rápido con Docker

```bash
docker compose up --build
```

La API queda disponible en `http://localhost:8000`, con documentación
interactiva autogenerada en:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Arranque en local sin Docker

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env  # y edita DATABASE_URL / JWT_SECRET_KEY

# Con una instancia de Postgres ya levantada:
alembic revision --autogenerate -m "esquema inicial"
alembic upgrade head

uvicorn app.main:app --reload
```

## Estructura del proyecto

```
app/
├── main.py              # entrypoint, registra los routers
├── config.py            # variables de entorno (pydantic-settings)
├── db.py                # engine y sesión SQLAlchemy
├── security.py          # hashing de password + JWT
├── models/               # modelos SQLAlchemy (Usuario, Club, Pista, PuntuacionPista, ValoracionClub)
├── schemas/                # schemas Pydantic de entrada/salida
├── routers/                 # endpoints agrupados por recurso
└── services/
    └── rating_service.py      # recalculo de medias cacheadas
alembic/                        # migraciones de base de datos
```

## Endpoints principales

| Recurso | Rutas |
|---|---|
| Auth | `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `GET /auth/me` |
| Clubes | `GET /clubes`, `GET /clubes/{id}`, `POST /clubes`, `PUT /clubes/{id}`, `DELETE /clubes/{id}` |
| Pistas | `GET /clubes/{club_id}/pistas`, `GET /pistas/{id}`, `POST /clubes/{club_id}/pistas`, `PUT /pistas/{id}`, `DELETE /pistas/{id}` |
| Puntuaciones de pista | `GET/POST /pistas/{pista_id}/puntuaciones`, `GET/DELETE /pistas/{pista_id}/puntuaciones/mia` |
| Valoraciones de club | `GET/POST /clubes/{club_id}/valoraciones`, `GET/DELETE /clubes/{club_id}/valoraciones/mia` |

## Notas de diseño

- Los endpoints `POST` de puntuaciones/valoraciones son **upsert**: si el
  usuario autenticado ya puntuó esa pista (o valoró ese club), se actualiza
  su voto existente en lugar de crear un duplicado — garantizado por las
  restricciones `UNIQUE` del esquema SQL.
- `club.pistas_puntuacion_media` es la **media global** de todas las
  puntuaciones de todas las pistas del club (no la media de las medias por
  pista), calculada en `rating_service.py`.
- Los endpoints de escritura de admin (crear/editar/borrar club o pista) no
  llevan protección de rol todavía — están marcados con `# NOTA` en el
  código como pendiente de añadir `Depends(requiere_admin)`.

## Despliegue en Oracle Cloud Free Tier

Este proyecto se despliega en una instancia Ampere A1 (ARM) del Always Free
tier, usando Docker Compose directamente sobre la VM (sin dominio/TLS por
ahora, IP pública directa en el puerto 80).

**1. Preparar la VM** (Ubuntu, una vez):

```bash
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# cerrar sesión y volver a entrar para que el grupo tenga efecto
```

Abre los puertos 22, 80 y 443 en dos sitios: la **Security List** del VCN en
la consola de Oracle, y el firewall interno de la propia VM (`iptables`),
que viene activo por defecto en las imágenes Ubuntu de OCI — es el despiste
más habitual al desplegar aquí.

**2. Clonar y arrancar:**

```bash
git clone <url-del-repo> ~/padel-api
cd ~/padel-api
cp .env.prod.example .env.prod   # y edita con secretos reales
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build
```

**3. Despliegue automático (GitHub Actions):**

Cada push a `main` ejecuta los tests y, si pasan, se conecta por SSH a la VM
y relanza los contenedores. Configura estos secretos en GitHub
(*Settings → Secrets and variables → Actions*):

| Secreto | Valor |
|---|---|
| `ORACLE_HOST` | IP pública de la VM |
| `ORACLE_USER` | Usuario SSH (normalmente `ubuntu`) |
| `ORACLE_SSH_KEY` | Clave privada SSH (la pareja de la que subiste al crear la instancia) |

> Nota sobre el free tier: a mediados de 2026 Oracle redujo el límite
> Always Free de las instancias Ampere A1 de 4 OCPUs/24GB a 2 OCPUs/12GB
> (pool compartido por tenancy). Para esta API + Postgres, 2 OCPUs/12GB es
> de sobra.

Cuando el proyecto tenga dominio propio, el siguiente paso natural es
añadir un servicio Caddy delante de `api` en `docker-compose.prod.yml` para
TLS automático vía Let's Encrypt.


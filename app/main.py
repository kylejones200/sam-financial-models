from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from app.routers.ppa_single_owner import router as ppa_single_owner_router
from app.routers.ppa_leveraged_flip import router as ppa_leveraged_flip_router
from app.routers.ppa_all_equity_flip import router as ppa_all_equity_flip_router
from app.routers.ppa_sale_leaseback import router as ppa_sale_leaseback_router
from app.routers.ppa_merchant import router as ppa_merchant_router
from app.routers.ppa_community_solar import router as ppa_community_solar_router
from app.routers.btm import router as btm_router
from app.routers.solve import router as solve_router

app = FastAPI(title="SAM Financial Models API", version="0.1.0")

app.add_middleware(
CORSMiddleware,
allow_origins=[
"http://localhost:5173",
"http://127.0.0.1:5173",
"http://localhost:3000",
"http://127.0.0.1:3000",
"null", # file:// in some browsers
],
allow_credentials=True,
allow_methods=["*"],
allow_headers=["*"],
)

@app.get("/")
def root():
    return {
    "message": "SAM Financial Models API",
    "docs": "/docs",
    "health": "/health",
    "endpoints": [
    "POST /ppa/single-owner/compute",
    "POST /ppa/single-owner/solve-ppa (target IRR → PPA price)",
    "POST /ppa/leveraged-flip/compute",
    "POST /ppa/all-equity-flip/compute",
    "POST /ppa/sale-leaseback/compute",
    "POST /ppa/merchant/compute",
    "POST /ppa/community-solar/compute",
    "POST /btm/residential/compute",
    "POST /btm/commercial/compute",
    "POST /btm/third-party/compute",
    "POST /solve (target return -> price, any model)",
    ],
    }

@app.get("/health")
def health():
    return JSONResponse({"status": "ok"})


FAVICON_SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" fill="none">
<rect width="32" height="32" rx="6" fill="#161b22"/><path d="M8 22V10h2.5l3 7 3-7h2.5v12h-2v-7.2l-2.2 4.4h-1.6L11 14.8V22H8z" fill="#58a6ff"/>
<path d="M20 22v-8c0-1.1.9-2 2-2s2 .9 2 2v8h-2v-3h-1v3h-1zm2-5v-1.5c0-.3-.2-.5-.5-.5s-.5.2-.5.5V17h1z" fill="#58a6ff"/>
</svg>"""


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(content=FAVICON_SVG, media_type="image/svg+xml")

app.include_router(ppa_single_owner_router, prefix="/ppa", tags=["ppa"]) 
app.include_router(ppa_leveraged_flip_router, prefix="/ppa", tags=["ppa"]) 
app.include_router(ppa_all_equity_flip_router, prefix="/ppa", tags=["ppa"]) 
app.include_router(ppa_sale_leaseback_router, prefix="/ppa", tags=["ppa"]) 
app.include_router(ppa_merchant_router, prefix="/ppa", tags=["ppa"]) 
app.include_router(ppa_community_solar_router, prefix="/ppa", tags=["ppa"]) 
app.include_router(btm_router, prefix="/btm", tags=["btm"])
app.include_router(solve_router, tags=["solve"])

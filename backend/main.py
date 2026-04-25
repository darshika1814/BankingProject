from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from routes.accounts     import router as accounts_router
from routes.transactions import router as transactions_router
 
# ── App ────────────────────────────────────────────────────────────────────────
 
app = FastAPI(
    title       = "Banking Transactions API",
    description = (
        "A complete banking backend supporting account management, "
        "deposits, withdrawals, transfers, and transaction history."
    ),
    version = "1.0.0",
    docs_url    = "/docs",
    redoc_url   = "/redoc",
)
 
# ── CORS (adjust origins for production) ──────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["*"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)
 
# ── Global exception handler ───────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error", "detail": str(exc)},
    )
 
# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(accounts_router)
app.include_router(transactions_router)
 
# ── Health check ───────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Banking API is running 🏦"}
 
 
# ── Run ────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
from fastapi import FastAPI

from router.agent_router import router as agent_router  


app = FastAPI()


app.include_router(agent_router, prefix="/agent")

def main():
    print("Hello from abc!")

if __name__ == "__main__":
    main()

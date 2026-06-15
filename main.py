from fastapi import FastAPI

from router.agent_router import router as agent_router  # ✅ 正确

# 创建 FastAPI 实例 - 移到最外层
app = FastAPI()

# 注册 agent 路由
app.include_router(agent_router, prefix="/agent")

def main():
    print("Hello from abc!")

if __name__ == "__main__":
    main()
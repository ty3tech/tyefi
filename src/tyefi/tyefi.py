import asyncio as aio

from utils.ls import *
from utils.log import *
from utils.linq import *



class Tyefi:
    def __init__(self):
        pass
    
    async def run(self):
        print("Hello, Tyefi!")



async def main():
    tyefi = Tyefi()
    await tyefi.run()
    

if __name__ == "__main__":
    aio.run(main())
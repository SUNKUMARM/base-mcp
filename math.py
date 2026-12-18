from mcp.server.fastmcp import FastMCP


mcp = FastMCP("math-server")

@mcp.tool()
def addition(*num:int)->int:
    """
    Add multiple numbers and return the total.
    """
    total = sum(num)
    return total

@mcp.tool()
def substract(a:int, b:int)->int:
    """
    Substract two numbers and return the difference.
    """
    return a-b


@mcp.tool()
def multipilcation(a:int,b:int)-> int:
    """
    Multiply two numbers and returns the total.
    """
    return a*b


@mcp.tool()
def divide(a:int,b:int)->float:
    """
    Divide two numbers and returns the value.
    """
    if b == 0:
        raise ValueError("Cannot divide by zero.")
        
    return a/b

if __name__ == "__main__":
    mcp.run()
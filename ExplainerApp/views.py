from django.shortcuts import render
import ast
import subprocess
import sys
import json
from io import StringIO

#Create your views here.

def home(request):
    return render(request,"home.html")

def timeComplexity(code):
    loop_count= code.count("for") + code.count("while")
    if loop_count >= 2:
        return "0(n^2) - Nested loops detected"
    elif loop_count == 1:
        return "0(n) - Single loops detected"
    else:
        return "0(1) - No loops detected"
    
def pythonExec(code, level):
    steps= []
    variables_list = {}
    output = ""
    lines= code.splitlines()
    local_env= {}
    def clean_variables(env):
        return {
            k: v for k, v in env.items()
            if not k.startswith("__") and not callable(v)
        }
    def trace(frame, event, arg):
        if event== "line":
            lineno= frame.f_lineno
            line= lines[lineno-1].strip()
            variables= frame.f_locals.copy()
            if level == "beginner":
                if line.startswith("print"):
                    explanation="Prints output to the screen."
                elif line.startswith("for"):
                    explanation= "Starts a loop that repeats a block of code a fixed number of times."
                elif line.startswith("while"):
                    explanation= "Starts a loop that repeats a blocks of code while a condition is true."
                elif line.startswith("if"):
                    explanation= "Checks a condition and executes code if it is true."
                elif line.startswith("def"):
                    explanation= "Reusable blocks of code that performs a specific tasks."
                elif "=" in line:
                    explanation="Assigns a value to a variable"
                else:
                    explanation= "Executes a statement"
            else:
                try:
                    node= ast.parse(line).body[0]
                    explanation= pythonAST(node)
                except Exception:
                    explanation= "Advanced AST explanation not available"
            steps.append({
                "line_no": lineno,
                "code": line,
                "explanation": explanation,
                "variables": clean_variables(local_env)
            })
        return trace
    old_stdout= sys.stdout
    sys.stdout= StringIO()
    sys.settrace(trace)
    try:
            exec(code, {}, local_env)
            output= sys.stdout.getvalue()
    except Exception as e:
        # explanation += f"(Error: {e})" 
        steps.append({
            "line_no": "-",
            "code": "Runtime Error",
            "explanation": str(e),
            "variables": {}
        })    
        output= ""
    finally:
        sys.settrace(None)
        sys.stdout= old_stdout
    return steps

def pythonAST(node):
    if isinstance(node, ast.Assign):
        return "Assigns a value to a variable"
    elif isinstance(node, ast.For):
        return "Repeats over a sequence"
    elif isinstance(node, ast.While):
        return ""
    elif isinstance(node, ast.If):
        return "Checks a condition and executes a code based on it"
    elif isinstance(node, ast.Expr):
        return "Executes an expression"
    elif isinstance(node, ast.Call):
        return "Calls a function"
    elif isinstance(node, ast.BinOp):
        return "Performs an arithmetic or logical operation"
    elif isinstance(node, ast.Compare):
        return "Compare two values"
    elif isinstance(node, ast.FunctionDef):
        return "Defines a function"
    else:
        return f"Executes a {type(node).__name__} statement"
    
def JS_Exec(code):
    try:
        process= subprocess.Popen(
            ["node", "JSExec.js"],
            stdin= subprocess.PIPE,
            stdout= subprocess.PIPE,
            stderr=subprocess.PIPE,
            text= True
        )
        stdout, stderr= process.communicate(code)
        if stderr:
            return [], "", stderr
        result= json.loads(stdout)
        return result.get("steps", []), result.get("output",""), ""
    except Exception as e:
        return [], "", str(e)
    
def code_explainer(request):
    steps= []
    output= ""
    complexity= ""
    error= ""
    if request.method== "POST":
        code= request.POST.get("code","")
        level= request.POST.get("level","beginner")
        language= request.POST.get("language","python")
        complexity= timeComplexity(code)
        if language== "python":
            steps= pythonExec(code,level)
            error= ""
        elif language== "javascript":
            steps,output,error= JS_Exec(code)
    return render(request,"home.html",{
        "steps": steps,
        "output": output,
        "complexity":complexity,
        "error": error
    })
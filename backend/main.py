
import ast
import logging
import os
import operator

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from pydantic import BaseModel


# ==================================================
# 1. ENVIRONMENT CONFIGURATION
# ==================================================

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
MOCK_AI = os.getenv("MOCK_AI", "true").lower() == "true"

client = None

if not MOCK_AI:
    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing. Check your .env file.")

    client = OpenAI(api_key=api_key)

print(f"Mock AI Mode: {'Enabled' if MOCK_AI else 'Disabled'}")


# ==================================================
# 2. LOGGING
# ==================================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ==================================================
# 3. FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="Genius Dev AI API",
    description="Backend API for Genius Dev AI",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# 4. REQUEST MODEL
# ==================================================

class ExplainRequest(BaseModel):
    language: str
    code: str


# ==================================================
# 5. HOME AND HEALTH ENDPOINTS
# ==================================================

@app.get("/")
def home():
    return {
        "message": "Welcome to Genius Dev AI Backend!",
        "status": "Running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Genius Dev AI Backend",
        "mode": "mock" if MOCK_AI else "openai"
    }


# ==================================================
# 6. OPERATOR EXPLANATIONS
# ==================================================

def explain_operator(op):

    operators = {
        ast.Add: "adds two values",
        ast.Sub: "subtracts the second value from the first",
        ast.Mult: "multiplies two values",
        ast.Div: "divides the first value by the second",
        ast.FloorDiv: "performs floor division",
        ast.Mod: "calculates the remainder",
        ast.Pow: "raises a value to a power",
        ast.Eq: "checks whether two values are equal",
        ast.NotEq: "checks whether two values are different",
        ast.Lt: "checks whether the first value is smaller",
        ast.LtE: "checks whether the first value is smaller or equal",
        ast.Gt: "checks whether the first value is greater",
        ast.GtE: "checks whether the first value is greater or equal"
    }

    return operators.get(type(op), "performs an operation")


# ==================================================
# 7. LINE-BY-LINE EXPLANATION
# ==================================================

def explain_line(line):

    stripped = line.strip()

    if not stripped:
        return "Blank line used for code readability."

    if stripped.startswith("#"):
        return "Comment: provides information to the programmer."

    if stripped.startswith("def "):
        return "Defines a function that can be reused."

    if stripped.startswith("return "):
        return "Returns a result from the current function."

    if stripped.startswith("if "):
        return "Checks a condition and executes code when it is true."

    if stripped.startswith("elif "):
        return "Checks another condition if the previous condition was false."

    if stripped == "else:":
        return "Executes when the preceding condition is false."

    if stripped.startswith("for "):
        return "Starts a loop that iterates over a sequence."

    if stripped.startswith("while "):
        return "Repeats instructions while a condition is true."

    if stripped.startswith("print("):
        return "Displays information in the terminal."

    if stripped.startswith("import "):
        return "Imports a module into the program."

    if stripped.startswith("from "):
        return "Imports selected functionality from a module."

    if "=" in stripped and "==" not in stripped:
        return "Assigns a value to a variable."

    return "Executes a Python statement."


# ==================================================
# 8. AST-BASED MOCK EXPLANATION ENGINE
# ==================================================

def generate_mock_explanation(language: str, code: str):

    language = language.strip()
    lines = code.splitlines()

    explanation = f"""
# Code Explanation

**Programming Language:** {language}

## 1. Overview

This program is written in {language}.
It contains {len(lines)} source lines.

## 2. Source Code

```{language.lower()}
{code}
```
"""

    # Currently support detailed AST analysis for Python
    if language.lower() != "python":

        explanation += """
## 3. Analysis

Detailed AST-based analysis is currently available
for Python code only.

Support for other programming languages
will be added in future milestones.

## 4. Conclusion

Generated by Genius Dev AI Mock Mode.
"""

        return explanation

    # Parse Python source
    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return f"""
# Code Explanation

**Programming Language:** Python

## Syntax Error

- Error: {error.msg}
- Line: {error.lineno}

Please correct the syntax and try again.
"""

    # --------------------------------------------------
    # FUNCTION ANALYSIS
    # --------------------------------------------------

    explanation += "\n## 3. Function Analysis\n"

    functions = [
        node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]

    if functions:

        for function in functions:

            parameters = [
                arg.arg for arg in function.args.args
            ]

            explanation += f"\n### {function.name}()\n"

            explanation += (
                f"- Parameters: {', '.join(parameters) if parameters else 'None'}\n"
            )

            # Explain return statements with their conditions
            for node in function.body:

                if isinstance(node, ast.Return):

                    if isinstance(node.value, ast.BinOp):
                        explanation += (
                            f"- Returns a result that "
                            f"{explain_operator(node.value.op)}.\n"
                        )

                    elif isinstance(node.value, ast.Constant):
                        explanation += (
                            f"- Returns `{node.value.value}`.\n"
                        )

                elif isinstance(node, ast.If):

                    explanation += (
                        "- Uses a conditional statement to select "
                        "which instructions to execute.\n"
                    )

                    condition = ast.unparse(node.test)

                    explanation += (
                        f"- Condition: `{condition}`.\n"
                    )

                    for branch in node.body:
                        if isinstance(branch, ast.Return):
                            explanation += (
                                f"- If the condition is true, "
                                f"returns `{ast.unparse(branch.value)}`.\n"
                            )

                    for branch in node.orelse:
                        if isinstance(branch, ast.Return):
                            explanation += (
                                f"- Otherwise, returns "
                                f"`{ast.unparse(branch.value)}`.\n"
                            )

    else:
        explanation += "\nNo functions detected.\n"

    # --------------------------------------------------
    # VARIABLE ANALYSIS
    # --------------------------------------------------

    explanation += "\n## 4. Variable Analysis\n"

    variables = []

    for node in ast.walk(tree):

        if isinstance(node, ast.Assign):

            for target in node.targets:
                if isinstance(target, ast.Name):
                    variables.append((target.id, node.value))

        elif isinstance(node, ast.AnnAssign):

            if isinstance(node.target, ast.Name):
                variables.append((node.target.id, node.value))

    if variables:

        for name, value in variables:

            if isinstance(value, ast.Constant):
                explanation += (
                    f"\n- `{name}` stores the value `{value.value}`."
                )
            else:
                explanation += (
                    f"\n- `{name}` stores the expression "
                    f"`{ast.unparse(value)}`."
                )

    else:
        explanation += "\nNo variable assignments detected.\n"

    # --------------------------------------------------
    # CONDITIONAL ANALYSIS
    # --------------------------------------------------

    explanation += "\n\n## 5. Conditional Statements\n"

    conditions = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.If)
    ]

    if conditions:

        for condition in conditions:
            explanation += (
                f"\n- Line {condition.lineno}: "
                f"`{ast.unparse(condition.test)}`"
            )

    else:
        explanation += "\nNo conditional statements detected.\n"

    # --------------------------------------------------
    # LOOP ANALYSIS
    # --------------------------------------------------

    explanation += "\n\n## 6. Loop Analysis\n"

    loops = [
        node for node in ast.walk(tree)
        if isinstance(node, (ast.For, ast.While))
    ]

    if loops:

        for loop in loops:

            loop_type = (
                "for" if isinstance(loop, ast.For) else "while"
            )

            explanation += (
                f"\n- A `{loop_type}` loop is used on line {loop.lineno}."
            )

    else:
        explanation += "\nNo loops detected.\n"

    # --------------------------------------------------
    # PRINT ANALYSIS
    # --------------------------------------------------

    explanation += "\n\n## 7. Output Analysis\n"

    print_calls = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "print"
    ]

    explanation += (
        f"\n- Found {len(print_calls)} print statement(s)."
    )

    explanation += (
        "\n- `print()` displays information in the terminal."
    )

    # --------------------------------------------------
    # RETURN ANALYSIS
    # --------------------------------------------------

    explanation += "\n\n## 8. Return Analysis\n"

    returns = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Return)
    ]

    explanation += (
        f"\n- Found {len(returns)} return statement(s)."
    )

    explanation += """

## 9. Conclusion

This explanation was generated using
Genius Dev AI's AST-based rule engine.

**Note:** This is static code analysis,
not a real AI-generated explanation.
"""

    # --------------------------------------------------
    # LINE-BY-LINE ANALYSIS
    # --------------------------------------------------

    explanation += "\n## 10. Line-by-Line Explanation\n"

    for number, line in enumerate(lines, start=1):

        if line.strip():

            explanation += (
                f"\n- **Line {number}:** `{line.strip()}`"
                f"\n  - {explain_line(line)}\n"
            )

    return explanation


# ==================================================
# 9. SAFE PYTHON OUTPUT PREDICTOR
# ==================================================

def predict_python_output(code: str):

    if len(code) > 10000:
        return "Code is too large for the mock output predictor."

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return "Cannot predict output: Invalid Python syntax."

    variables = {}
    functions = {}
    output = []

    # Supported arithmetic operations
    binary_operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow
    }

    comparison_operations = {
        ast.Eq: operator.eq,
        ast.NotEq: operator.ne,
        ast.Lt: operator.lt,
        ast.LtE: operator.le,
        ast.Gt: operator.gt,
        ast.GtE: operator.ge
    }

    class ReturnValue:
        def __init__(self, value):
            self.value = value

    def evaluate(node):

        if isinstance(node, ast.Constant):
            return node.value

        if isinstance(node, ast.Name):

            if node.id in variables:
                return variables[node.id]

            raise ValueError(f"Unknown variable: {node.id}")

        if isinstance(node, ast.BinOp):

            left = evaluate(node.left)
            right = evaluate(node.right)

            operation = binary_operations.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported arithmetic operator")

            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Power operation exceeds prediction limit")

            return operation(left, right)

        if isinstance(node, ast.Compare):

            left = evaluate(node.left)

            for op, comparator in zip(
                node.ops, node.comparators
            ):

                right = evaluate(comparator)

                operation = comparison_operations.get(type(op))

                if operation is None:
                    raise ValueError("Unsupported comparison")

                if not operation(left, right):
                    return False

                left = right

            return True

        if isinstance(node, ast.UnaryOp):

            value = evaluate(node.operand)

            if isinstance(node.op, ast.USub):
                return -value

            if isinstance(node.op, ast.UAdd):
                return +value

            if isinstance(node.op, ast.Not):
                return not value

        if isinstance(node, ast.Call):

            if (
                isinstance(node.func, ast.Name)
                and node.func.id == "print"
            ):

                values = [
                    evaluate(argument)
                    for argument in node.args
                ]

                output.append(" ".join(map(str, values)))
                return None

            if (
                isinstance(node.func, ast.Name)
                and node.func.id in functions
            ):

                arguments = [
                    evaluate(argument)
                    for argument in node.args
                ]

                return run_function(node.func.id, arguments)

            raise ValueError("Unsupported function call")

        raise ValueError(
            f"Unsupported expression: {type(node).__name__}"
        )

    def execute_statement(statement):

        if isinstance(statement, ast.Return):

            value = (
                evaluate(statement.value)
                if statement.value else None
            )

            return ReturnValue(value)

        if isinstance(statement, ast.Assign):

            value = evaluate(statement.value)

            for target in statement.targets:

                if isinstance(target, ast.Name):
                    variables[target.id] = value
                else:
                    raise ValueError("Unsupported assignment target")

        elif isinstance(statement, ast.Expr):

            evaluate(statement.value)

        elif isinstance(statement, ast.If):

            condition = evaluate(statement.test)

            selected = (
                statement.body if condition
                else statement.orelse
            )

            for child in selected:

                result = execute_statement(child)

                if isinstance(result, ReturnValue):
                    return result

        else:
            raise ValueError(
                f"Unsupported statement: {type(statement).__name__}"
            )

        return None

    def run_function(name, arguments):

        function = functions[name]

        parameters = [
            arg.arg for arg in function.args.args
        ]

        if len(arguments) != len(parameters):
            raise ValueError("Incorrect number of arguments")

        previous_variables = variables.copy()

        variables.update(dict(zip(parameters, arguments)))

        try:

            for statement in function.body:

                result = execute_statement(statement)

                if isinstance(result, ReturnValue):
                    return result.value

            return None

        finally:

            variables.clear()
            variables.update(previous_variables)

    try:

        if len(tree.body) > 500:
            raise ValueError("Program exceeds prediction limit")

        # Register supported functions
        for node in tree.body:

            if isinstance(node, ast.FunctionDef):

                if node.decorator_list:
                    raise ValueError("Decorated functions are unsupported")

                functions[node.name] = node

        # Process top-level statements
        for node in tree.body:

            if isinstance(node, ast.FunctionDef):
                continue

            execute_statement(node)

        return (
            "\n".join(output)
            if output
            else "No output produced."
        )

    except Exception as error:

        logger.warning("Output prediction unavailable: %s", error)

        return f"Output prediction unavailable: {error}"


# ==================================================
# 10. CODE EXPLAINER API
# ==================================================

@app.post("/explain")
def explain_code(request: ExplainRequest):

    if not request.language.strip():

        raise HTTPException(
            status_code=400,
            detail="Please select a programming language."
        )

    if not request.code.strip():

        raise HTTPException(
            status_code=400,
            detail="Please provide source code."
        )

    # --------------------------------------------------
    # FREE MOCK MODE
    # --------------------------------------------------

    if MOCK_AI:

        explanation = generate_mock_explanation(
            request.language,
            request.code
        )

        if request.language.strip().lower() == "python":

            predicted_output = predict_python_output(
                request.code
            )

            explanation += f"""

## 11. Expected Output

```text
{predicted_output}
```

**Note:** Output prediction uses a limited AST-based
interpreter and supports only selected Python syntax.
"""

        return {
            "message": "Code explained successfully!",
            "language": request.language,
            "mode": "mock",
            "explanation": explanation
        }

    # --------------------------------------------------
    # REAL OPENAI MODE
    # --------------------------------------------------

    try:

        response = client.responses.create(
            model="gpt-4.1-mini",
            instructions=(
                "You are Genius Dev AI, an expert programming tutor. "
                "Explain code in beginner-friendly language. "
                "Explain functions, variables, operators, conditions, "
                "loops and important lines step by step. "
                "Describe expected output when possible. "
                "Use clear Markdown formatting."
            ),
            input=f"""
Programming Language: {request.language}

Source Code:

{request.code}

Explain this code step by step.
"""
        )

        return {
            "message": "Code explained successfully!",
            "language": request.language,
            "mode": "openai",
            "explanation": response.output_text
        }

    except Exception:

        logger.exception("OpenAI API request failed")

        raise HTTPException(
            status_code=502,
            detail="AI explanation service is temporarily unavailable."
        )

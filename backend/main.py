
import ast
import logging
import os
import operator
import re

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from pydantic import BaseModel

from language_analyzer import analyze_code
from code_reviewer import review_code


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
    allow_origin_regex=r"https://.*\.vercel\.app",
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


def describe_python_expression(node):
    """Describe a Python expression using its AST structure."""

    if node is None:
        return "no value"

    if isinstance(node, ast.BinOp):
        left = ast.unparse(node.left)
        right = ast.unparse(node.right)
        verbs = {
            ast.Add: "adding",
            ast.Sub: "subtracting",
            ast.Mult: "multiplying",
            ast.Div: "dividing",
            ast.FloorDiv: "performing floor division on",
            ast.Mod: "calculating the remainder when dividing",
            ast.Pow: "raising",
        }
        operation = verbs.get(type(node.op))
        if operation == "raising":
            return f"the result of {operation} `{left}` to the power of `{right}`"
        if operation == "performing floor division on":
            return f"the result of {operation} `{left}` by `{right}`"
        if operation == "calculating the remainder when dividing":
            return f"the result of {operation} `{left}` by `{right}`"
        if operation:
            return f"the result of {operation} `{left}` and `{right}`"
        return f"the expression `{ast.unparse(node)}`"

    if isinstance(node, ast.Compare):
        return f"the condition `{ast.unparse(node)}`"

    if isinstance(node, ast.Call):
        function_name = ast.unparse(node.func)
        arguments = ", ".join(ast.unparse(arg) for arg in node.args)
        return (
            f"the function `{function_name}()` with arguments `{arguments}`"
            if arguments else f"the function `{function_name}()`"
        )

    return f"the expression `{ast.unparse(node)}`"


def build_python_line_explanations(tree, lines):
    """Build line explanations from Python AST nodes without executing code."""

    explanations = {}

    for node in ast.walk(tree):
        line_number = getattr(node, "lineno", None)
        if not line_number:
            continue

        message = None

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = [arg.arg for arg in node.args.args]
            params = ", ".join(args) if args else "no parameters"
            message = (
                f"Defines the function `{node.name}()` with {params}. "
                "The function body runs when the function is called."
            )

        elif isinstance(node, ast.ClassDef):
            message = f"Defines the class `{node.name}`, which groups related data and behavior."

        elif isinstance(node, ast.Assign):
            targets = ", ".join(ast.unparse(target) for target in node.targets)
            value_description = describe_python_expression(node.value)
            message = f"Assigns {value_description} to `{targets}`."

        elif isinstance(node, ast.AnnAssign):
            target = ast.unparse(node.target)
            annotation = ast.unparse(node.annotation)
            if node.value is not None:
                message = (
                    f"Declares `{target}` with the type annotation `{annotation}` "
                    f"and assigns {describe_python_expression(node.value)}."
                )
            else:
                message = f"Declares `{target}` with the type annotation `{annotation}`."

        elif isinstance(node, ast.AugAssign):
            target = ast.unparse(node.target)
            value = ast.unparse(node.value)
            operator_symbol = {
                ast.Add: "+=", ast.Sub: "-=", ast.Mult: "*=",
                ast.Div: "/=", ast.FloorDiv: "//=", ast.Mod: "%=",
                ast.Pow: "**=", ast.BitAnd: "&=", ast.BitOr: "|=",
            }.get(type(node.op), "an augmented assignment operator")
            message = (
                f"Updates `{target}` using `{operator_symbol}` with `{value}`. "
                "This combines an operation with reassignment."
            )

        elif isinstance(node, ast.If):
            message = (
                f"Checks the condition `{ast.unparse(node.test)}`. "
                "The if-block runs when the condition evaluates to true."
            )

        elif isinstance(node, ast.For):
            message = (
                f"Starts a for loop that assigns each item from "
                f"`{ast.unparse(node.iter)}` to `{ast.unparse(node.target)}` "
                "before running the loop body."
            )

        elif isinstance(node, ast.AsyncFor):
            message = "Starts an asynchronous for loop over an asynchronous iterable."

        elif isinstance(node, ast.While):
            message = (
                f"Repeats the loop body while `{ast.unparse(node.test)}` "
                "evaluates to true."
            )

        elif isinstance(node, ast.Return):
            if node.value is None:
                message = "Ends the current function and returns no explicit value."
            else:
                message = (
                    f"Returns {describe_python_expression(node.value)} "
                    "to the code that called this function."
                )

        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            function_name = ast.unparse(call.func)
            arguments = ", ".join(ast.unparse(arg) for arg in call.args)

            if function_name == "print":
                message = (
                    f"Calls `print()` to display "
                    f"{'the supplied values' if arguments else 'an empty line'} "
                    "in the terminal."
                )
            else:
                message = (
                    f"Calls `{function_name}()`"
                    f"{f' with arguments `{arguments}`' if arguments else ''}. "
                    "The function performs its defined operation."
                )

        elif isinstance(node, ast.Import):
            names = ", ".join(alias.name for alias in node.names)
            message = f"Imports the module(s) `{names}` so their functionality can be used."

        elif isinstance(node, ast.ImportFrom):
            names = ", ".join(alias.name for alias in node.names)
            message = f"Imports `{names}` from the `{node.module or ''}` module."

        elif isinstance(node, ast.Break):
            message = "Immediately exits the nearest enclosing loop."

        elif isinstance(node, ast.Continue):
            message = "Skips the remaining statements in this iteration and starts the next loop iteration."

        elif isinstance(node, ast.Pass):
            message = "Uses `pass` as a placeholder statement; it performs no operation."

        elif isinstance(node, ast.Raise):
            message = "Raises an exception, interrupting normal execution unless it is handled."

        elif isinstance(node, ast.Try):
            message = "Starts exception-handling logic with a try block and one or more handlers."

        if message:
            explanations.setdefault(line_number, message)

    return explanations


# ==================================================
# 8. JAVASCRIPT RULE-BASED EXPLANATION ENGINE
# ==================================================

def explain_javascript_line(line: str) -> str:
    """Explain common JavaScript statements without executing the code."""

    stripped = line.strip()

    if not stripped:
        return "Blank line used to improve code readability."

    if stripped.startswith(("//", "/*", "*", "*/")):
        return "Comment: provides notes for developers and is not executed as a statement."

    if re.match(r"^(async\s+)?function\b", stripped):
        return "Declares a reusable function. The parameters inside parentheses receive values when the function is called."

    if re.match(r"^(const|let|var)\s+\w+\s*=\s*\([^)]*\)\s*=>", stripped):
        return "Declares a variable and assigns an arrow function to it."

    if re.match(r"^(const|let|var)\s+\w+\s*=.*=>", stripped):
        return "Declares a variable and assigns an arrow function to it."

    if re.match(r"^(const|let|var)\s+", stripped):
        declaration = re.match(r"^(const|let|var)\s+(\w+)", stripped)
        keyword = declaration.group(1) if declaration else "variable"
        name = declaration.group(2) if declaration else ""
        descriptions = {
            "const": "Declares a block-scoped binding that cannot be reassigned",
            "let": "Declares a block-scoped variable that can be reassigned",
            "var": "Declares a function-scoped or globally scoped variable",
        }
        return f"{descriptions[keyword]}{f' named `{name}`' if name else ''}."

    if re.match(r"^if\s*\(", stripped):
        return "Checks a condition. The following block runs when the condition evaluates to true."

    if re.match(r"^(?:}\s*)?else\s+if\s*\(", stripped):
        return "Checks another condition when the preceding if/else-if condition was false."

    if stripped.startswith("else"):
        return "Runs the following block when the preceding if/else-if conditions were false."

    if re.match(r"^for\s*\(", stripped) or re.match(r"^for\s+.*\s+(of|in)\s+", stripped):
        return "Starts a loop that repeats the block for a sequence or while its loop condition allows."

    if re.match(r"^while\s*\(", stripped):
        return "Repeats the following block while its condition evaluates to true."

    if re.match(r"^do\s*\{?", stripped):
        return "Begins a do-while loop, which checks its condition after running the block."

    if re.match(r"^switch\s*\(", stripped):
        return "Starts a switch statement that selects a case based on the expression's value."

    if re.match(r"^case\b", stripped):
        return "Marks a case branch inside a switch statement."

    if stripped.startswith("default:"):
        return "Marks the default switch branch when no case matches."

    if re.match(r"^console\.(log|info|warn|error|debug)\s*\(", stripped):
        method = re.match(r"^console\.(\w+)", stripped).group(1)
        return f"Calls `console.{method}()` to write a message or value to the browser or runtime console."

    if stripped.startswith("return"):
        return "Returns a value from the current function and ends that function's execution."

    if stripped.startswith("import ") or stripped.startswith("import{") or stripped.startswith("import {"):
        return "Imports code or values exported by another JavaScript module."

    if stripped.startswith("export "):
        return "Makes a declaration or value available to other JavaScript modules."

    if stripped.startswith("throw "):
        return "Throws an exception, transferring control to an applicable error handler."

    if stripped.startswith("try"):
        return "Begins a try block containing code that may throw an exception."

    if stripped.startswith("catch"):
        return "Begins an error-handling block that receives an exception from the try block."

    if stripped.startswith("finally"):
        return "Begins a block that runs after try/catch processing, whether or not an exception occurred."

    if stripped.startswith("break"):
        return "Exits the nearest loop or switch statement."

    if stripped.startswith("continue"):
        return "Skips to the next iteration of the nearest loop."

    if stripped in ("}", "};", "});", ")") or stripped.startswith("}"):
        return "Closes a code block or expression started earlier."

    if re.match(r"^[\w$.\[\]]+\s*(\+\+|--);?$", stripped):
        return "Increments or decrements the referenced variable."

    if re.match(r"^[\w$.\[\]]+\s*(\+=|-=|\*=|/=|%=)\s*", stripped):
        return "Updates a variable using a compound assignment operator."

    if re.match(r"^[\w$.\[\]]+\s*=\s*", stripped) and not re.match(r"^(==|===|=>)", stripped):
        return "Assigns a new value or expression to a variable or property."

    if stripped == "{" or stripped.endswith("=> {"):
        return "Opens a block of code."

    return "Executes a JavaScript expression or statement. Its exact effect depends on the surrounding code."


def generate_javascript_explanation(code: str) -> str:
    """Create a beginner-friendly, rule-based JavaScript explanation."""

    lines = code.splitlines()
    explanation = """
## 3. JavaScript Analysis

This explanation uses Genius Dev AI's JavaScript rule-based analyzer.
It describes recognizable syntax patterns and does not execute the submitted code.

## 4. Line-by-Line Explanation
"""

    for number, line in enumerate(lines, start=1):
        if line.strip():
            explanation += (
                f"\n- **Line {number}:** `{line.strip()}`"
                f"\n  - {explain_javascript_line(line)}\n"
            )

    explanation += """

## 5. Conclusion

The explanation is generated using static, rule-based analysis.
It does not guarantee that the program is logically correct or predict runtime output.
"""
    return explanation


# ==================================================
# 9. JAVA RULE-BASED EXPLANATION ENGINE
# ==================================================

def explain_java_line(line: str) -> str:
    """Explain common Java statements without executing the code."""

    stripped = line.strip()

    if not stripped:
        return "Blank line used to improve code readability."

    if stripped.startswith(("//", "/*", "*", "*/")):
        return "Comment: provides notes for developers and is not executed as a statement."

    if re.match(r"^(package|import)\s+", stripped):
        return "Declares a package or imports a class or package for use in this Java source file."

    if re.match(r"^(public\s+|private\s+|protected\s+)?(abstract\s+|final\s+)?class\s+", stripped):
        return "Declares a Java class, which groups data and methods into a type."

    if re.match(r"^(public\s+|private\s+|protected\s+)?(static\s+)?(final\s+)?(void|byte|short|int|long|float|double|char|boolean|[A-Z]\w*(?:<[^>]+>)?)\s+\w+\s*\([^;]*\)\s*(?:throws\s+[^\{]+)?\{?\s*$", stripped):
        return "Declares a method. Its parameters receive input values when the method is called."

    if re.match(r"^(public\s+|private\s+|protected\s+)?(static\s+)?(final\s+)?(byte|short|int|long|float|double|char|boolean|String)\s+\w+\s*(=|;)", stripped):
        match = re.match(r"^(?:(?:public|private|protected|static|final)\s+)*(?:byte|short|int|long|float|double|char|boolean|String)\s+(\w+)", stripped)
        name = match.group(1) if match else "variable"
        return f"Declares a Java variable named `{name}` with an explicit data type."

    if re.match(r"^if\s*\(", stripped):
        return "Checks a Boolean condition. The following block runs when the condition is true."

    if re.match(r"^(?:}\s*)?else\s+if\s*\(", stripped):
        return "Checks another condition when the preceding if/else-if condition was false."

    if re.match(r"^(?:}\s*)?else\b", stripped):
        return "Runs the following block when the preceding if condition was false."

    if re.match(r"^for\s*\(", stripped):
        return "Starts a for loop, which repeats its block according to its initialization, condition, and update expressions."

    if re.match(r"^while\s*\(", stripped):
        return "Repeats the following block while its condition evaluates to true."

    if re.match(r"^do\s*\{?", stripped):
        return "Begins a do-while loop, which checks its condition after executing the block."

    if re.match(r"^switch\s*\(", stripped):
        return "Starts a switch statement that selects a case based on an expression's value."

    if re.match(r"^case\s+", stripped):
        return "Defines one possible branch in a switch statement."

    if stripped.startswith("default:"):
        return "Defines the default switch branch when no case matches."

    if re.match(r"^System\.(out|err)\.(print|println|printf)\s*\(", stripped):
        method = re.match(r"^System\.(?:out|err)\.(\w+)", stripped).group(1)
        return f"Calls `System.out.{method}()` to write text or formatted output to the console."

    if stripped.startswith("return"):
        return "Returns a value from the current method, or exits it when no value is supplied."

    if stripped.startswith("throw "):
        return "Throws an exception so that an applicable error handler can process it."

    if stripped.startswith("try"):
        return "Begins a try block containing code that may throw an exception."

    if stripped.startswith("catch"):
        return "Begins a catch block that handles a matching exception from the try block."

    if stripped.startswith("finally"):
        return "Begins a finally block that runs after try/catch processing."

    if stripped.startswith("break"):
        return "Exits the nearest loop or switch statement."

    if stripped.startswith("continue"):
        return "Skips to the next iteration of the nearest loop."

    if stripped in ("{", "}", "};"):
        return "Opens a code block." if stripped == "{" else "Closes a code block started earlier."

    if re.match(r"^[\w$]+\s*(\+\+|--)\s*;?$", stripped):
        return "Increments or decrements the referenced variable."

    if re.match(r"^[\w$]+\s*(\+=|-=|\*=|/=|%=)\s*", stripped):
        return "Updates a variable using a compound assignment operator."

    if re.match(r"^[\w$]+\s*=\s*", stripped) and not re.match(r"^(==|!=|<=|>=)", stripped):
        return "Assigns a new value or expression to a variable."

    return "Executes a Java statement. Its exact effect depends on the surrounding code."


def generate_java_explanation(code: str) -> str:
    """Create a beginner-friendly, rule-based Java explanation."""

    explanation = """
## 3. Java Analysis

This explanation uses Genius Dev AI's Java rule-based analyzer.
It describes recognizable syntax patterns and does not execute the submitted code.

## 4. Line-by-Line Explanation
"""

    for number, line in enumerate(code.splitlines(), start=1):
        if line.strip():
            explanation += (
                f"\n- **Line {number}:** `{line.strip()}`"
                f"\n  - {explain_java_line(line)}\n"
            )

    explanation += """

## 5. Conclusion

The explanation is generated using static, rule-based analysis.
It does not guarantee that the program is logically correct or predict runtime output.
"""
    return explanation


# ==================================================
# 8. C RULE-BASED EXPLANATION ENGINE
# ==================================================

def explain_c_line(line: str) -> str:
    """Explain common C statements without executing the code."""

    stripped = line.strip()

    if not stripped:
        return "Blank line used to improve code readability."

    if stripped.startswith(("//", "/*", "*", "*/")):
        return "Comment: provides notes for developers and is not executed as a statement."

    if re.match(r"^#\s*include\b", stripped):
        return "Includes a header file so the program can use declarations provided by that library."

    if re.match(r"^#\s*define\b", stripped):
        return "Defines a preprocessor macro that is substituted during preprocessing."

    if re.match(r"^(?:static\s+)?(?:int|void|char|float|double|long|short|unsigned|signed|_Bool)\b.*\([^;]*\)\s*\{?\s*$", stripped):
        return "Declares a C function. Its return type describes the kind of value it can return, and its parameters receive input values."

    if re.match(r"^(?:const\s+)?(?:unsigned\s+|signed\s+)?(?:short\s+|long\s+)?(?:int|char|float|double|void|_Bool)\s+[*\s]*[A-Za-z_]\w*\s*(?:\[[^]]*\])?\s*(?:=.*)?;?$", stripped):
        match = re.search(r"([A-Za-z_]\w*)\s*(?:\[[^]]*\])?\s*(?:=|;|$)", stripped)
        name = match.group(1) if match else "variable"
        return f"Declares a C variable named `{name}` with an explicit data type."

    if re.match(r"^if\s*\(", stripped):
        return "Checks a condition. The following block runs when the expression evaluates to a non-zero value (true in C)."

    if re.match(r"^(?:}\s*)?else\s+if\s*\(", stripped):
        return "Checks another condition when the preceding if/else-if condition was false."

    if re.match(r"^(?:}\s*)?else\b", stripped):
        return "Runs the following block when the preceding if condition was false."

    if re.match(r"^for\s*\(", stripped):
        return "Starts a for loop with initialization, a continuation condition, and an update expression."

    if re.match(r"^while\s*\(", stripped):
        return "Repeats the following block while its condition evaluates to a non-zero value."

    if re.match(r"^do\s*\{?", stripped):
        return "Begins a do-while loop, which checks its condition after executing the loop body."

    if re.match(r"^switch\s*\(", stripped):
        return "Starts a switch statement that selects a case based on the value of an expression."

    if re.match(r"^case\b", stripped):
        return "Marks one branch of a switch statement for a matching case value."

    if stripped.startswith("default:"):
        return "Marks the default switch branch when no case label matches."

    if re.match(r"^(?:printf|fprintf|sprintf|puts|putchar)\s*\(", stripped):
        function_name = re.match(r"^(\w+)", stripped).group(1)
        descriptions = {
            "printf": "Writes formatted output to the standard output stream.",
            "fprintf": "Writes formatted output to the specified stream.",
            "sprintf": "Formats output into a character buffer.",
            "puts": "Writes a string followed by a newline to standard output.",
            "putchar": "Writes a single character to standard output.",
        }
        return f"Calls `{function_name}()`; {descriptions[function_name]}"

    if stripped.startswith("return"):
        return "Returns a value from the current function and ends that function's execution."

    if stripped.startswith("break"):
        return "Exits the nearest loop or switch statement."

    if stripped.startswith("continue"):
        return "Skips the remaining statements in the current iteration and proceeds to the next iteration of the loop."

    if stripped in ("{", "}", "};"):
        return "Opens a code block." if stripped == "{" else "Closes a code block or declaration started earlier."

    if re.match(r"^[A-Za-z_]\w*\s*(\+\+|--)\s*;?$", stripped):
        return "Increments or decrements the referenced variable."

    if re.match(r"^[A-Za-z_]\w*\s*(\+=|-=|\*=|/=|%=)\s*", stripped):
        return "Updates a variable using a compound assignment operator."

    if re.match(r"^[A-Za-z_]\w*\s*=", stripped) and not re.match(r"^(==|!=|<=|>=)", stripped):
        return "Assigns a new value or expression to a variable."

    return "Executes a C statement or expression. Its exact effect depends on the surrounding code."


def generate_c_explanation(code: str) -> str:
    """Create a beginner-friendly, rule-based C explanation."""

    explanation = """
## 3. C Analysis

This explanation uses Genius Dev AI's C rule-based analyzer.
It describes recognizable syntax patterns and does not execute the submitted code.

## 4. Line-by-Line Explanation
"""

    for number, line in enumerate(code.splitlines(), start=1):
        if line.strip():
            explanation += (
                f"\n- **Line {number}:** `{line.strip()}`"
                f"\n  - {explain_c_line(line)}\n"
            )

    explanation += """

## 5. Conclusion

The explanation is generated using static, rule-based analysis.
It does not guarantee that the program is logically correct or predict runtime output.
"""
    return explanation


# ==================================================
# 9. C++ RULE-BASED EXPLANATION ENGINE
# ==================================================

def explain_cpp_line(line: str) -> str:
    """Explain common C++ statements without executing the code."""

    stripped = line.strip()

    if not stripped:
        return "Blank line used to improve code readability."

    if stripped.startswith(("//", "/*", "*", "*/")):
        return "Comment: provides notes for developers and is not executed as a statement."

    if re.match(r"^#\s*include\b", stripped):
        return "Includes a header file that provides declarations for library features used by the program."

    if re.match(r"^#\s*define\b", stripped):
        return "Defines a preprocessor macro that is substituted during preprocessing."

    if re.match(r"^using\s+namespace\s+\w+\s*;", stripped):
        return "Makes names from the specified namespace available without repeatedly writing its namespace prefix."

    if re.match(r"^namespace\s+\w+", stripped):
        return "Declares a namespace that groups related identifiers and helps avoid naming conflicts."

    if re.match(r"^(?:template\s*<.*>)", stripped):
        return "Begins a template declaration, allowing code to work with different data types."

    if re.match(r"^(?:class|struct)\s+\w+", stripped):
        kind = "class" if stripped.startswith("class") else "struct"
        return f"Declares a C++ {kind}, which defines a user-defined type containing members."

    if re.match(r"^(?:public|private|protected)\s*:", stripped):
        access = stripped.split(":", 1)[0]
        return f"Sets the {access} access level for the following class or struct members."

    # Function declaration/definition (common return types and constructors).
    if re.match(r"^(?:(?:inline|static|virtual|constexpr|explicit)\s+)*(?:[\w:<>*&]+\s+)+\w+\s*\([^;]*\)\s*(?:const\s*)?(?:noexcept\s*)?\{?\s*$", stripped):
        return "Declares or defines a C++ function. Its parameters receive values, and its return type describes the result it can provide."

    # Common typed variable declarations.
    if re.match(r"^(?:(?:const|static|constexpr|unsigned|signed|long|short)\s+)*(?:int|char|float|double|bool|auto|std::string|string|size_t|long long)\s+[*&\s]*[A-Za-z_]\w*\s*(?:=.*)?;?$", stripped):
        match = re.search(r"([A-Za-z_]\w*)\s*(?:=|;|$)", stripped)
        name = match.group(1) if match else "variable"
        return f"Declares a C++ variable named `{name}` and optionally initializes it with a value."

    if re.match(r"^if\s*\(", stripped):
        return "Checks a condition. The following block runs when the condition evaluates to true."

    if re.match(r"^(?:}\s*)?else\s+if\s*\(", stripped):
        return "Checks another condition when the preceding if/else-if condition was false."

    if re.match(r"^(?:}\s*)?else\b", stripped):
        return "Runs the following block when the preceding if condition was false."

    if re.match(r"^for\s*\(", stripped):
        return "Starts a for loop, which repeats its body according to its initialization, condition, and update expressions."

    if re.match(r"^while\s*\(", stripped):
        return "Repeats the following block while its condition evaluates to true."

    if re.match(r"^do\s*\{?", stripped):
        return "Begins a do-while loop, which checks its condition after executing the loop body."

    if re.match(r"^switch\s*\(", stripped):
        return "Starts a switch statement that selects a case based on an expression's value."

    if re.match(r"^case\b", stripped):
        return "Marks a branch of a switch statement for a matching case value."

    if stripped.startswith("default:"):
        return "Marks the default switch branch when no case label matches."

    if re.match(r"^(?:std::)?cout\s*<<", stripped):
        return "Uses the C++ output stream to send text or values to the standard output."

    if re.match(r"^(?:std::)?cin\s*>>", stripped):
        return "Uses the C++ input stream to read values from standard input."

    if re.search(r"(?:^|<<\s*)endl\b", stripped):
        return "Uses `endl` to insert a newline into the output stream and flush the stream."

    if re.match(r"^return\b", stripped):
        return "Returns a value from the current function and ends that function's execution."

    if re.match(r"^try\b", stripped):
        return "Begins a try block containing code that may throw an exception."

    if re.match(r"^catch\s*\(", stripped):
        return "Begins a catch block that handles a matching exception thrown from a try block."

    if stripped.startswith("throw "):
        return "Throws an exception so that an applicable catch block can handle it."

    if stripped.startswith("break"):
        return "Exits the nearest loop or switch statement."

    if stripped.startswith("continue"):
        return "Skips the remaining statements in the current iteration and proceeds to the next iteration."

    if stripped in ("{", "}", "};"):
        return "Opens a code block." if stripped == "{" else "Closes a code block or declaration started earlier."

    if re.match(r"^[A-Za-z_]\w*\s*(\+\+|--)\s*;?$", stripped):
        return "Increments or decrements the referenced variable."

    if re.match(r"^[A-Za-z_]\w*\s*(\+=|-=|\*=|/=|%=)\s*", stripped):
        return "Updates a variable using a compound assignment operator."

    if re.match(r"^[A-Za-z_]\w*\s*=\s*", stripped) and not re.match(r"^(==|!=|<=|>=)", stripped):
        return "Assigns a new value or expression to a variable."

    return "Executes a C++ statement or expression. Its exact effect depends on the surrounding code."


def generate_cpp_explanation(code: str) -> str:
    """Create a beginner-friendly, rule-based C++ explanation."""

    explanation = """
## 3. C++ Analysis

This explanation uses Genius Dev AI's C++ rule-based analyzer.
It describes recognizable syntax patterns and does not execute the submitted code.

## 4. Line-by-Line Explanation
"""

    for number, line in enumerate(code.splitlines(), start=1):
        if line.strip():
            explanation += (
                f"\n- **Line {number}:** `{line.strip()}`"
                f"\n  - {explain_cpp_line(line)}\n"
            )

    explanation += """

## 5. Conclusion

The explanation is generated using static, rule-based analysis.
It does not guarantee that the program is logically correct or predict runtime output.
"""
    return explanation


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

    # Python uses its AST-based explanation engine.
    # JavaScript and Java use dedicated rule-based line explanation engines.
    if language.lower() in ("javascript", "js"):
        return explanation + generate_javascript_explanation(code)

    if language.lower() == "java":
        return explanation + generate_java_explanation(code)

    if language.lower() == "c":
        return explanation + generate_c_explanation(code)

    if language.lower() in ("cpp", "c++"):
        return explanation + generate_cpp_explanation(code)

    # Other non-Python languages currently receive structural analysis.
    if language.lower() != "python":
        explanation += """
## 3. Analysis

Detailed language-specific structural analysis is provided
by the Tree-sitter analyzer in the API response.

This mock mode does not execute the submitted program or
predict its runtime output for non-Python languages.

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

    line_explanations = build_python_line_explanations(tree, lines)

    for number, line in enumerate(lines, start=1):
        if line.strip():
            line_explanation = line_explanations.get(
                number,
                explain_line(line),
            )

            explanation += (
                f"\n- **Line {number}:** `{line.strip()}`"
                f"\n  - {line_explanation}\n"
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


def format_structural_analysis(analysis: dict) -> str:
    """Format Tree-sitter results as a readable Markdown section."""

    statistics = analysis.get("statistics", {})

    function_names = statistics.get("function_names", [])
    class_names = statistics.get("class_names", [])
    variable_names = statistics.get("variable_names", [])
    parameter_names = statistics.get("parameter_names", [])
    function_parameters = statistics.get("function_parameters", {})

    conditional_count = statistics.get("conditionals", 0)
    loop_count = statistics.get("loops", 0)

    syntax_errors = analysis.get("syntax_errors", [])
    has_syntax_errors = analysis.get(
        "has_syntax_errors",
        bool(syntax_errors),
    )

    def display_names(items):
        if not items:
            return "None detected"
        return ", ".join(str(item) for item in items)

    if has_syntax_errors:
        syntax_summary = f"{len(syntax_errors)} issue(s) detected"
    else:
        syntax_summary = "No syntax errors detected by the parser"

    if function_parameters:
        parameter_lines = []

        for function_name, parameters in function_parameters.items():
            parameter_text = display_names(parameters)
            parameter_lines.append(
                f"- **{function_name}():** {parameter_text}"
            )

        function_parameter_summary = "\n".join(parameter_lines)
    else:
        function_parameter_summary = "No function parameters detected."

    return f"""

## Tree-sitter Structural Analysis

- **Functions:** {display_names(function_names)}
- **Classes:** {display_names(class_names)}
- **Variables:** {display_names(variable_names)}
- **Parameters:** {display_names(parameter_names)}
- **Conditional statements:** {conditional_count}
- **Loops:** {loop_count}
- **Parser result:** {syntax_summary}

### Function Parameters

{function_parameter_summary}

**Important:** Tree-sitter analyzes code structure. It does not execute code
or guarantee that the program is logically correct.
"""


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

        try:
            structural_analysis = analyze_code(
                request.language,
                request.code
            )
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error))

        explanation = generate_mock_explanation(
            request.language,
            request.code
        )
        explanation += format_structural_analysis(structural_analysis)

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

        structural_analysis = analyze_code(
            request.language,
            request.code
        )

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
            "explanation": response.output_text + format_structural_analysis(structural_analysis)
        }

    except Exception:

        logger.exception("OpenAI API request failed")

        raise HTTPException(
            status_code=502,
            detail="AI explanation service is temporarily unavailable."
        )

# ==================================================
# 11. CODE REVIEWER API
# ==================================================

@app.post("/review")
def review_source_code(request: ExplainRequest):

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

    try:
        result = review_code(
            request.language,
            request.code
        )

        return {
            "message": "Code reviewed successfully!",
            "mode": "static",
            "review": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        logger.exception("Code review failed")

        raise HTTPException(
            status_code=500,
            detail="Code review service encountered an unexpected error."
        )

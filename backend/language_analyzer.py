
from tree_sitter_language_pack import get_language
from tree_sitter import Parser


# ==================================================
# 1. SUPPORTED PROGRAMMING LANGUAGES
# ==================================================

SUPPORTED_LANGUAGES = {
    "python": "python",
    "java": "java",
    "c": "c",
    "cpp": "cpp",
    "c++": "cpp",
    "javascript": "javascript",
    "js": "javascript",
}


def get_supported_language(language: str):
    """Normalize and validate the programming language."""

    return SUPPORTED_LANGUAGES.get(language.strip().lower())


# ==================================================
# 2. EXTRACT NODE TEXT
# ==================================================

def get_node_text(node, source_bytes):
    """Return the source text represented by a syntax node."""

    if node is None:
        return None

    return source_bytes[
        node.start_byte:node.end_byte
    ].decode("utf-8")


# ==================================================
# 3. EXTRACT FUNCTION NAME
# ==================================================

def extract_function_name(node, source_bytes):
    """Extract function names from different syntax trees."""

    name_node = node.child_by_field_name("name")

    if name_node:
        return get_node_text(name_node, source_bytes)

    # C and C++ function declarations
    declarator = node.child_by_field_name("declarator")

    while declarator:
        if declarator.type == "identifier":
            return get_node_text(declarator, source_bytes)

        declarator = declarator.child_by_field_name("declarator")

    return None


# ==================================================
# 4. EXTRACT CLASS NAME
# ==================================================

def extract_class_name(node, source_bytes):
    """Extract class names from syntax trees."""

    name_node = node.child_by_field_name("name")

    if name_node:
        return get_node_text(name_node, source_bytes)

    return None


# ==================================================
# 5. EXTRACT VARIABLE NAME
# ==================================================

def extract_variable_name(node, source_bytes):
    """Extract variable names across supported languages."""

    # Python assignment: x = 10
    if node.type == "assignment":
        name_node = node.child_by_field_name("left")

        if name_node and name_node.type == "identifier":
            return get_node_text(name_node, source_bytes)

    # Java and JavaScript declarations
    name_node = node.child_by_field_name("name")

    if name_node:
        return get_node_text(name_node, source_bytes)

    # C and C++ declarations
    declarator = node.child_by_field_name("declarator")

    while declarator:
        if declarator.type == "identifier":
            return get_node_text(declarator, source_bytes)

        declarator = declarator.child_by_field_name("declarator")

    return None


# ==================================================
# 6. EXTRACT FUNCTION PARAMETERS
# ==================================================

def find_parameter_container(node):
    """
    Find a function's parameter container.

    Some languages expose a parameters field directly.
    C and C++ may place parameters inside a declarator.
    """

    parameters_node = node.child_by_field_name("parameters")

    if parameters_node:
        return parameters_node

    declarator = node.child_by_field_name("declarator")

    while declarator:
        for child in declarator.named_children:
            if child.type in (
                "parameter_list",
                "formal_parameters",
            ):
                return child

        declarator = declarator.child_by_field_name("declarator")

    return None


def extract_parameter_name(parameter_node, source_bytes):
    """Extract a single parameter name."""

    # Direct identifier, common in Python and JavaScript
    if parameter_node.type == "identifier":
        return get_node_text(parameter_node, source_bytes)

    # Parameter nodes that expose a name field
    name_node = parameter_node.child_by_field_name("name")

    if name_node:
        return extract_parameter_name(name_node, source_bytes)

    # JavaScript assignment/default parameters
    if parameter_node.type in (
        "default_parameter",
        "assignment_pattern",
    ):
        name_node = (
            parameter_node.child_by_field_name("left")
            or parameter_node.child_by_field_name("name")
        )

        if name_node:
            return extract_parameter_name(name_node, source_bytes)

    # C and C++ parameter declarations
    declarator = parameter_node.child_by_field_name("declarator")

    while declarator:
        if declarator.type == "identifier":
            return get_node_text(declarator, source_bytes)

        declarator = declarator.child_by_field_name("declarator")

    # Python typed parameters and JavaScript rest parameters
    # Look for a direct identifier child, avoiding type annotations.
    for child in parameter_node.named_children:
        if child.type == "identifier":
            return get_node_text(child, source_bytes)

    return None


def extract_parameter_names(node, source_bytes):
    """Extract all supported function parameter names."""

    parameters_node = find_parameter_container(node)

    if not parameters_node:
        return []

    parameters = []

    for parameter_node in parameters_node.named_children:
        parameter_name = extract_parameter_name(
            parameter_node,
            source_bytes,
        )

        if parameter_name:
            parameters.append(parameter_name)

    return list(dict.fromkeys(parameters))


# ==================================================
# 7. MULTI-LANGUAGE CODE ANALYZER
# ==================================================

def analyze_code(language: str, code: str):
    """
    Parse and analyze source code.

    Supported languages:
    Python, Java, C, C++, JavaScript.

    This analyzer does not execute submitted code.
    """

    if not isinstance(language, str):
        return {
            "success": False,
            "error": "Language must be a string.",
        }

    if not isinstance(code, str):
        return {
            "success": False,
            "error": "Source code must be a string.",
        }

    normalized_language = get_supported_language(language)

    if not normalized_language:
        return {
            "success": False,
            "error": f"Unsupported language: {language}",
        }

    if not code.strip():
        return {
            "success": False,
            "error": "Source code cannot be empty.",
        }

    if len(code) > 50000:
        return {
            "success": False,
            "error": "Code exceeds the 50,000-character limit.",
        }

    try:
        # Initialize parser
        language_object = get_language(normalized_language)
        parser = Parser(language_object)

        # Parse source code
        source_bytes = code.encode("utf-8")
        tree = parser.parse(source_bytes)
        root = tree.root_node

        # Analysis collections
        functions = []
        classes = []
        variables = []
        parameters = []
        function_parameters = {}

        conditionals = 0
        loops = 0
        syntax_errors = []

        # ==================================================
        # 8. RECURSIVE SYNTAX TREE ANALYSIS
        # ==================================================

        def visit(node):
            nonlocal conditionals, loops

            node_type = node.type

            # ----------------------------------------------
            # Function detection and parameter extraction
            # ----------------------------------------------

            if node_type in (
                "function_definition",
                "function_declaration",
                "method_declaration",
            ):
                function_name = extract_function_name(
                    node,
                    source_bytes,
                )

                if function_name:
                    functions.append(function_name)

                    function_args = extract_parameter_names(
                        node,
                        source_bytes,
                    )

                    function_parameters[function_name] = function_args
                    parameters.extend(function_args)

            # ----------------------------------------------
            # Class detection
            # ----------------------------------------------

            if node_type in (
                "class_definition",
                "class_declaration",
            ):
                class_name = extract_class_name(
                    node,
                    source_bytes,
                )

                if class_name:
                    classes.append(class_name)

            # ----------------------------------------------
            # Variable detection
            # ----------------------------------------------

            if node_type in (
                "assignment",
                "variable_declarator",
                "init_declarator",
            ):
                variable_name = extract_variable_name(
                    node,
                    source_bytes,
                )

                if variable_name:
                    variables.append(variable_name)

            # ----------------------------------------------
            # Conditional detection
            # ----------------------------------------------

            if node_type in (
                "if_statement",
                "if_expression",
                "conditional_expression",
            ):
                conditionals += 1

            # ----------------------------------------------
            # Loop detection
            # ----------------------------------------------

            if node_type in (
                "for_statement",
                "while_statement",
                "for_in_statement",
                "enhanced_for_statement",
            ):
                loops += 1

            # ----------------------------------------------
            # Syntax error detection
            # ----------------------------------------------

            if node.type == "ERROR" or node.is_missing:
                syntax_errors.append({
                    "type": node.type,
                    "line": node.start_point.row + 1,
                    "message": "Possible syntax error or missing token.",
                })

            # Visit child nodes
            for child in node.children:
                visit(child)

        visit(root)

        # ==================================================
        # 9. CLEAN AND REMOVE DUPLICATES
        # ==================================================

        variables = list(dict.fromkeys(variables))
        parameters = list(dict.fromkeys(parameters))
        functions = list(dict.fromkeys(functions))
        classes = list(dict.fromkeys(classes))

        # ==================================================
        # 10. ANALYSIS RESULT
        # ==================================================

        return {
            "success": True,
            "language": normalized_language,
            "root_type": root.type,

            "has_syntax_errors": (
                root.has_error or bool(syntax_errors)
            ),

            "syntax_errors": syntax_errors,

            "statistics": {
                "functions": len(functions),
                "function_names": functions,

                "classes": len(classes),
                "class_names": classes,

                "variables": len(variables),
                "variable_names": variables,

                "parameters": len(parameters),
                "parameter_names": parameters,

                "function_parameters": function_parameters,

                "conditionals": conditionals,
                "loops": loops,

                "source_lines": len(code.splitlines()),
            },
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error),
        }

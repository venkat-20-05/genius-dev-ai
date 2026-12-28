
import re


def get_suggestion(language, category, message):
    """Return a specific improvement based on the detected issue."""

    message_lower = message.lower()

    if "hardcoded credential" in message_lower:
        return "Store sensitive values in environment variables or a secure secret manager. Never commit passwords or API keys to GitHub."

    if "long" in message_lower:
        return "Break this statement into smaller lines and use meaningful variable names to improve readability."

    if "todo" in message_lower or "unfinished work" in message_lower:
        return "Complete the pending task, or create a tracked issue with a clear description and deadline."

    if "print statement" in message_lower:
        return "Remove unnecessary print statements. Use the logging module when application logs are required."

    if "every exception" in message_lower:
        return "Catch a specific exception type, such as ValueError or FileNotFoundError, and handle it appropriately."

    if "eval()" in message_lower:
        return "Avoid eval(). Use safer alternatives such as ast.literal_eval() when parsing Python literals."

    if "wildcard imports" in message_lower:
        return "Import only the required functions or classes explicitly, for example: from math import sqrt."

    if "console.log" in message_lower:
        return "Remove unnecessary console.log statements before production, or use a suitable logging solution."

    if "strict equality" in message_lower:
        return "Use === or !== where appropriate to avoid unexpected type coercion in JavaScript."

    if "var" in message_lower:
        return "Use const for values that are not reassigned and let for values that need reassignment."

    if "system.out.println" in message_lower:
        return "Use a logging framework such as java.util.logging or SLF4J for configurable application logging."

    if "empty catch block" in message_lower:
        return "Handle the exception appropriately, log useful details, or document why ignoring it is intentional."

    if "gets()" in message_lower:
        return "Replace gets() with fgets() and specify the maximum input size to help prevent buffer overflows."

    if "strcpy()" in message_lower:
        return "Check the destination buffer capacity before copying. Consider a bounded alternative such as snprintf() where appropriate."

    if "using namespace std" in message_lower:
        return "Use explicit std:: prefixes, such as std::cout and std::string, to avoid namespace conflicts."

    if "endl" in message_lower:
        return "Use '\\n' instead of endl when you do not need to flush the output buffer."

    return "Review this code section and consider a clearer, safer implementation."


def add_finding(findings, severity, category, message, line, language):

    # Prevent identical findings on the same line
    for finding in findings:
        if (
            finding["severity"] == severity
            and finding["category"] == category
            and finding["message"] == message
            and finding["line"] == line
        ):
            return

    suggestion = get_suggestion(language, category, message)

    findings.append({
        "severity": severity,
        "category": category,
        "message": message,
        "suggestion": suggestion,
        "line": line
    })


def review_code(language, code):

    language = language.strip().lower()

    if language not in ["python", "java", "javascript", "c", "c++"]:
        raise ValueError("Unsupported programming language.")

    if not code.strip():
        raise ValueError("Please provide source code.")

    if len(code) > 50000:
        raise ValueError("Source code must not exceed 50,000 characters.")

    findings = []
    lines = code.splitlines()

    for line_number, line in enumerate(lines, start=1):

        stripped = line.strip()

        if not stripped:
            continue

        # Long line detection
        if len(line) > 100:
            add_finding(
                findings, "low", "Readability",
                "This line is quite long. Consider breaking it into smaller lines.",
                line_number, language
            )

        # TODO and FIXME comments
        if "TODO" in stripped or "FIXME" in stripped:
            add_finding(
                findings, "low", "Maintainability",
                "This comment indicates unfinished work that may need attention.",
                line_number, language
            )

        # Possible hardcoded credentials
        if re.search(
            r"""(?i)\b(password|passwd|secret|api_key|access_token)\s*=\s*["'][^"']+["']""",
            stripped
        ):
            add_finding(
                findings, "high", "Security",
                "Possible hardcoded credential detected. Use environment variables or a secure secret manager.",
                line_number, language
            )

        # PYTHON RULES
        if language == "python":

            if re.search(r"\bprint\s*\(", stripped):
                add_finding(
                    findings, "low", "Debugging",
                    "Check whether this print statement should remain in production code.",
                    line_number, language
                )

            if re.match(r"except\s*:", stripped):
                add_finding(
                    findings, "medium", "Error Handling",
                    "Avoid catching every exception without specifying an exception type.",
                    line_number, language
                )

            if re.search(r"\beval\s*\(", stripped):
                add_finding(
                    findings, "high", "Security",
                    "Avoid eval() with untrusted input because it can execute arbitrary expressions.",
                    line_number, language
                )

            if re.match(r"from\s+\S+\s+import\s+\*", stripped):
                add_finding(
                    findings, "low", "Maintainability",
                    "Avoid wildcard imports because they make dependencies less clear.",
                    line_number, language
                )

        # JAVASCRIPT RULES
        if language == "javascript":

            if re.search(r"\bconsole\.log\s*\(", stripped):
                add_finding(
                    findings, "low", "Debugging",
                    "Check whether this console.log statement should remain in production code.",
                    line_number, language
                )

            if re.search(r"(?<![=!])==(?!=)", stripped):
                add_finding(
                    findings, "low", "Code Quality",
                    "Consider using strict equality (===) where appropriate.",
                    line_number, language
                )

            if re.search(r"\bvar\s+\w+", stripped):
                add_finding(
                    findings, "low", "Code Quality",
                    "Consider using let or const instead of var.",
                    line_number, language
                )

        # JAVA RULES
        if language == "java":

            if "System.out.println(" in stripped:
                add_finding(
                    findings, "low", "Debugging",
                    "Consider using a logging framework instead of System.out.println in production code.",
                    line_number, language
                )

            if re.search(r"\bcatch\s*\([^)]*\)\s*\{\s*\}", stripped):
                add_finding(
                    findings, "medium", "Error Handling",
                    "Empty catch block detected. Handle the exception or document why it is ignored.",
                    line_number, language
                )

        # C RULES
        if language == "c":

            if re.search(r"\bgets\s*\(", stripped):
                add_finding(
                    findings, "high", "Security",
                    "Avoid gets(). It cannot limit input length and can cause buffer overflows.",
                    line_number, language
                )

            if re.search(r"\bstrcpy\s*\(", stripped):
                add_finding(
                    findings, "medium", "Security",
                    "strcpy() does not check destination buffer size. Review buffer bounds carefully.",
                    line_number, language
                )

        # C++ RULES
        if language == "c++":

            if "using namespace std" in stripped:
                add_finding(
                    findings, "low", "Maintainability",
                    "Avoid using namespace std in shared headers or large projects.",
                    line_number, language
                )

            if re.search(r"\bendl\b", stripped):
                add_finding(
                    findings, "low", "Performance",
                    "Consider using '\\n' when flushing the output buffer is unnecessary.",
                    line_number, language
                )

    # Count findings by severity
    summary = {
        "high": sum(1 for item in findings if item["severity"] == "high"),
        "medium": sum(1 for item in findings if item["severity"] == "medium"),
        "low": sum(1 for item in findings if item["severity"] == "low")
    }

    return {
        "language": language,
        "total_lines": len(lines),
        "total_issues": len(findings),
        "summary": summary,
        "findings": findings
    }

import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def parse_json_object(value):
    try:
        result = json.loads(value)
    except json.JSONDecodeError as exc:
        raise argparse.ArgumentTypeError(f"Invalid JSON: {exc}") from exc

    if not isinstance(result, dict):
        raise argparse.ArgumentTypeError("Student data must be a JSON object.")

    return result


def parse_student_id(value):
    try:
        student_id = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Student ID must be a positive integer.") from exc

    if student_id < 1:
        raise argparse.ArgumentTypeError("Student ID must be a positive integer.")

    return student_id


def print_response(body, search_term=None, field=None):
    text = body.decode("utf-8", errors="replace")
    try:
        result = json.loads(text) if text else {}
    except json.JSONDecodeError:
        result = text

    if search_term is not None:
        if not isinstance(result, list):
            print("Expected the server to return a list of students.", file=sys.stderr)
            return False

        search_term = search_term.casefold()
        if field:
            result = [
                student
                for student in result
                if isinstance(student, dict)
                and search_term in str(student.get(field, "")).casefold()
            ]
        else:
            result = [
                student
                for student in result
                if search_term in json.dumps(student, ensure_ascii=False).casefold()
            ]

    print(json.dumps(result, indent=2) if not isinstance(result, str) else result)
    return True


def send_request(server, method, path, payload=None, search_term=None, field=None):
    url = f"{server.rstrip('/')}{path}"
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    request = Request(url, data=body, headers=headers, method=method)

    try:
        with urlopen(request, timeout=10) as response:
            return 0 if print_response(response.read(), search_term, field) else 1
    except HTTPError as exc:
        print(f"HTTP {exc.code}:", file=sys.stderr)
        print_response(exc.read())
        return 1
    except URLError as exc:
        print(f"Could not connect to the Flask app: {exc.reason}", file=sys.stderr)
        return 1


def main():
    parser = argparse.ArgumentParser(
        description="Command-line client for the Student Management Flask API."
    )
    parser.add_argument(
        "--server",
        default="http://127.0.0.1:5000",
        help="Flask server address (default: http://127.0.0.1:5000)",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    list_parser = commands.add_parser("list", help="List all students")
    list_parser.add_argument(
        "--search",
        help="Case-insensitively search student data",
    )
    list_parser.add_argument(
        "--field",
        help="Limit the search to a student field, e.g. name",
    )

    add_parser = commands.add_parser("add", help="Add a student")
    add_parser.add_argument(
        "--data",
        required=True,
        type=parse_json_object,
        help='Student JSON object, e.g. \'{"id": 1, "name": "Ali"}\'',
    )

    update_parser = commands.add_parser("update", help="Replace a student record")
    update_parser.add_argument("student_id", type=parse_student_id, help="Student ID")
    update_parser.add_argument("--data", required=True, type=parse_json_object)

    delete_parser = commands.add_parser("delete", help="Delete a student")
    delete_parser.add_argument("student_id", type=parse_student_id, help="Student ID")

    args = parser.parse_args()

    if args.command == "list":
        if args.field and not args.search:
            parser.error("--field can only be used with --search")
        return send_request(
            args.server,
            "GET",
            "/students",
            search_term=args.search,
            field=args.field,
        )
    if args.command == "add":
        return send_request(args.server, "POST", "/students", args.data)
    if args.command == "update":
        return send_request(
            args.server, "PUT", f"/students/{args.student_id}", args.data
        )
    return send_request(args.server, "DELETE", f"/students/{args.student_id}")


if __name__ == "__main__":
    sys.exit(main())
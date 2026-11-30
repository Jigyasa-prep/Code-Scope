
from flask import Flask, render_template, request
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, BadZipFile

from analyzer.test_recommender import generate_test_recommendations
from analyzer.file_comparator import compare_projects
from analyzer.dependency_analyzer import analyze_dependencies
from analyzer.impact_analyzer import find_affected_files


app = Flask(__name__)

# Maximum uploaded file size: 50 MB
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

# ZIP extraction security limits
MAX_ARCHIVE_MEMBERS = 10_000
MAX_UNPACKED_SIZE = 200 * 1024 * 1024  # 200 MB


def extract_zip_safely(zip_file, destination):

    with ZipFile(zip_file) as archive:

        members = archive.infolist()

        # Check 1: Maximum number of ZIP members
        if len(members) > MAX_ARCHIVE_MEMBERS:
            raise ValueError(
                "ZIP archive contains too many files."
            )

        total_unpacked_size = 0

        for member in members:

            # Check 2: Reject password-protected files
            if member.flag_bits & 0x1:
                raise ValueError(
                    "Password-protected ZIP files are not supported."
                )

            # Check 3: Maximum extracted data size
            total_unpacked_size += member.file_size

            if total_unpacked_size > MAX_UNPACKED_SIZE:
                raise ValueError(
                    "ZIP archive exceeds the 200 MB extraction limit."
                )

            # Check 4: Prevent ZIP path traversal
            target_path = (
                destination / member.filename
            ).resolve()

            if not target_path.is_relative_to(
                destination.resolve()
            ):
                raise ValueError(
                    "Invalid ZIP file path detected."
                )

        # Extract only after all security checks pass
        archive.extractall(destination)


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    old_zip = request.files.get("old_zip")
    new_zip = request.files.get("new_zip")

    # Validate uploaded files
    if not old_zip or not new_zip:
        return "Please upload both ZIP files.", 400

    if not old_zip.filename.lower().endswith(".zip"):
        return "Old version must be a ZIP file.", 400

    if not new_zip.filename.lower().endswith(".zip"):
        return "New version must be a ZIP file.", 400

    try:

        with TemporaryDirectory() as temp_dir:

            base_path = Path(temp_dir)

            old_folder = base_path / "old"
            new_folder = base_path / "new"

            old_folder.mkdir()
            new_folder.mkdir()

            # Extract old and new project versions safely
            extract_zip_safely(old_zip, old_folder)
            extract_zip_safely(new_zip, new_folder)

            # Step 1: Compare project files
            results = compare_projects(
                old_folder,
                new_folder
            )

            # Step 2: Analyze dependencies and collect syntax errors
            syntax_errors = []

            old_dependencies = analyze_dependencies(
                old_folder,
                syntax_errors
            )

            new_dependencies = analyze_dependencies(
                new_folder,
                syntax_errors
            )

            # Step 3: Combine old and new dependencies
            dependencies = {
                **old_dependencies,
                **new_dependencies
            }

            # Step 4: Identify all changed files
            changed_files = (
                results["added"]
                + results["modified"]
                + results["deleted"]
            )

            # Step 5: Find potentially affected files
            affected_files = find_affected_files(
                changed_files,
                dependencies
            )

            # Step 6: Store analysis results
            results["dependencies"] = dependencies
            results["affected_files"] = affected_files
            results["syntax_errors"] = syntax_errors

            # Step 7: Generate testing recommendations
            results["test_recommendations"] = (
                generate_test_recommendations(results)
            )

            # Step 8: Display analysis results
            return render_template(
                "result.html",
                results=results
            )

    except BadZipFile:
        return "Invalid or corrupted ZIP file.", 400

    except ValueError as error:
        return str(error), 400


if __name__ == "__main__":

    app.run(debug=False)

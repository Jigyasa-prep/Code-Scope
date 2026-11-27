
from flask import Flask, render_template, request
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, BadZipFile

from analyzer.test_recommender import generate_test_recommendations
from analyzer.file_comparator import compare_projects
from analyzer.dependency_analyzer import analyze_dependencies
from analyzer.impact_analyzer import find_affected_files


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB


def extract_zip_safely(zip_file, destination):

    with ZipFile(zip_file) as archive:

        for member in archive.infolist():

            target_path = (
                destination / member.filename
            ).resolve()

            if not target_path.is_relative_to(
                destination.resolve()
            ):
                raise ValueError(
                    "Invalid ZIP file path detected."
                )

        archive.extractall(destination)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    old_zip = request.files.get("old_zip")
    new_zip = request.files.get("new_zip")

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

            extract_zip_safely(old_zip, old_folder)
            extract_zip_safely(new_zip, new_folder)

            # Step 1: Compare project files
            results = compare_projects(
                old_folder,
                new_folder
            )

            # Step 2: Analyze Python dependencies
            dependencies = analyze_dependencies(
                new_folder
            )

            # Step 3: Identify changed files
            changed_files = (
                results["added"] + results["modified"]
            )

            # Step 4: Find potentially affected files
            affected_files = find_affected_files(
                changed_files,
                dependencies
            )

            # Step 5: Store analysis results
            results["dependencies"] = dependencies
            results["affected_files"] = affected_files

            # Step 6: Generate testing recommendations
            results["test_recommendations"] = (
                generate_test_recommendations(results)
            )

            # Step 7: Display results
            return render_template(
                "result.html",
                results=results
            )

    except BadZipFile:
        return "Invalid or corrupted ZIP file.", 400

    except ValueError as error:
        return str(error), 400


if __name__ == "__main__":
    app.run(debug=True)

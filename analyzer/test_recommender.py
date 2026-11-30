
def generate_test_recommendations(results):

    recommendations = []

    added_files = results.get("added", [])
    deleted_files = results.get("deleted", [])
    modified_files = results.get("modified", [])
    affected_files = results.get("affected_files", [])

    # Recommendations for added files
    for filename in added_files:

        recommendations.append({
            "file": filename,
            "type": "New File",
            "test": f"Test the new functionality introduced in {filename}."
        })

    # Recommendations for modified files
    for filename in modified_files:

        recommendations.append({
            "file": filename,
            "type": "Modified File",
            "test": f"Run unit tests for the changed functionality in {filename}."
        })

    # Recommendations for deleted files
    for filename in deleted_files:

        recommendations.append({
            "file": filename,
            "type": "Deleted File",
            "test": f"Check that removing {filename} has not broken dependent functionality."
        })

    # Recommendations for potentially affected files
    for filename in affected_files:

        recommendations.append({
            "file": filename,
            "type": "Affected File",
            "test": f"Run regression tests for {filename}, as it may be affected by changes in its dependencies."
        })

    # General recommendation
    if recommendations:
        recommendations.append({
            "file": "Entire Project",
            "type": "General Test",
            "test": "Run the project's complete test suite before releasing the updated version."
        })

    else:
        recommendations.append({
            "file": "Entire Project",
            "type": "General Test",
            "test": "No Python file changes detected. Run basic application smoke tests."
        })

    return recommendations

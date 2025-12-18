import os
import sys
from datetime import datetime

from flask import render_template

# Add current directory to path
sys.path.append(os.getcwd())

try:
    from base import create_app

    app = create_app()


    # Mock data
    class MockUser:
        username = "TestUser"
        id = 1


    class MockStat:
        name = "Food"
        spent = 50
        limit = 100
        percent = 50
        color = "#FF0000"


    class MockCategory:
        name = "Food"
        id = 1


    class MockExpense:
        description = "Lunch"
        category = MockCategory()
        date = datetime.now()
        amount = 10.50


    mock_stats = [MockStat()]
    mock_expenses = [MockExpense()]
    mock_categories = [MockCategory()]
    chart_labels = ["Food"]
    chart_values = [50]

    with app.test_request_context('/dashboard'):
        print("Rendering dashboard.html...")
        rendered = render_template('user/dashboard.html',
                                   current_user=MockUser(),
                                   total=100.0,
                                   stats=mock_stats,
                                   expenses=mock_expenses,
                                   categories=mock_categories,
                                   chart_labels=chart_labels,
                                   chart_values=chart_values)

        print("Successfully rendered dashboard.html!")

        # Check for the style fix (previous)
        expected_style = 'style="width: 50%; background-color: #FF0000;"'
        if expected_style in rendered:
            print("Verified: Style attribute is correct.")
        else:
            print("WARNING: Style attribute check failed.")

        # Check for the new JSON data script
        expected_json_script = '<script id="chart-data" type="application/json">'
        if expected_json_script in rendered:
            print("Verified: JSON data script tag found.")
            # Check if data is inside
            if '{"labels": ["Food"], "values": [50]}' in rendered or '{"labels": ["Food"], "values": [50]} ' in rendered:
                print("Verified: JSON data content is correct.")
            else:
                print("WARNING: JSON data content verification failed. Check rendered output.")
                print(rendered[rendered.find(expected_json_script):rendered.find(expected_json_script) + 200])
        else:
            print("WARNING: JSON data script tag NOT found.")

except Exception as e:
    print(f"VERIFICATION FAILED: {e}")
    import traceback

    traceback.print_exc()

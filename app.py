import re
from flask import Flask, render_template_string, request, url_for
import mysql.connector

app = Flask(__name__)

# Database configuration matching your MySQL container setup
DB_CONFIG = {
    "host": "mysqldb",
    "user": "Francis Tang Xu Jie",
    "password": "2400667@sit.singaporetech.edu.sg",
    "database": "testdb",
}


def init_db():
  """Initializes the database and creates table '2400667' if it doesn't exist."""
  try:
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS 2400667 (
            id INT AUTO_INCREMENT PRIMARY KEY,
            query VARCHAR(255) NOT NULL,
            query_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """
    )
    conn.commit()
    cursor.close()
    conn.close()
  except Exception as e:
    print(f"Database Initialization Error: {e}")


def validate_input(term):
  """Backend OWASP C3 validation: checks length and blocks common SQLi/XSS patterns."""
  if not term or len(term) < 1 or len(term) > 100:
    return False

  # Patterns to detect potential XSS and SQL Injection attacks
  xss_pattern = re.compile(
      r"(<script.*?>.*?</script>|<.*?javascript:.*?>|<.*?on\w+\s*=)",
      re.IGNORECASE,
  )
  sqli_pattern = re.compile(
      r"(\b(union|select|insert|update|delete|drop|alter)\b|['\";--])",
      re.IGNORECASE,
  )

  if xss_pattern.search(term) or sqli_pattern.search(term):
    return False
  return True


# Frontend HTML Templates (combined for simplicity)
HOME_TEMPLATE = """
<!doctype html>
<html>
<head><title>Search Home</title></head>
<body>
    <h2>Search Application</h2>
    <form method="POST" onsubmit="return validateFrontend()">
        <input type="text" id="searchTerm" name="searchTerm" placeholder="Enter search term" required>
        <button type="submit">Submit</button>
    </form>
    <script>
    function validateFrontend() {
        let val = document.getElementById('searchTerm').value;
        if (val.length < 1 || val.length > 100) {
            alert('Input length must be between 1 and 100 characters.');
            document.getElementById('searchTerm').value = '';
            return false;
        }
        // Basic frontend OWASP C3 check for XSS & SQLi
        let attackPattern = /(<script|javascript:|['\";--]|union|select)/i;
        if (attackPattern.test(val)) {
            alert('Potential attack detected! Input cleared.');
            document.getElementById('searchTerm').value = '';
            return false;
        }
        return true;
    }
    </script>
</body>
</html>
"""

RESULT_TEMPLATE = """
<!doctype html>
<html>
<head><title>Search Results</title></head>
<body>
    <h2>Search Results Page</h2>
    <p>Search Term: <strong>{{ query }}</strong></p>
    <a href="{{ url_for('home') }}"><button>Return to Homepage</button></a>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
  if request.method == "POST":
    term = request.form.get("searchTerm", "").strip()

    # Backend Validation (OWASP Proactive Control C3)
    if not validate_input(term):
      # Clear input and remain on homepage if validation fails / attack detected
      return render_template_string(HOME_TEMPLATE)

    # Log valid query and query time into the '2400667' database table
    try:
      conn = mysql.connector.connect(**DB_CONFIG)
      cursor = conn.cursor()
      cursor.execute("INSERT INTO 2400667 (query) VALUES (%s)", (term,))
      conn.commit()
      cursor.close()
      conn.close()
    except Exception as e:
      print(f"Database Insert Error: {e}")

    return render_template_string(RESULT_TEMPLATE, query=term)

  return render_template_string(HOME_TEMPLATE)


if __name__ == "__main__":
  init_db()
  app.run(host="0.0.0.0", port=5000)
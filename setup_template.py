"""
Creates template.html from the existing llm-dashboard.html by adding DYNAMIC markers.
Run: python setup_template.py
"""
import os
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(BASE_DIR, "..", "llm-dashboard.html")
TARGET = os.path.join(BASE_DIR, "template.html")

with open(SOURCE, "r", encoding="utf-8") as f:
    html = f.read()

# 1. RANKING section: between <div id="rankingList"> and </div> before Tab 2
html = html.replace(
    '            <div id="rankingList">\n',
    '            <div id="rankingList">\n<!-- DYNAMIC:RANKING_START -->\n'
)
html = html.replace(
    '            </div>\n        </div>\n    </div>\n\n    <!-- Tab 2: Dimension -->',
    '<!-- DYNAMIC:RANKING_END -->\n            </div>\n        </div>\n    </div>\n\n    <!-- Tab 2: Dimension -->'
)

# 2. DIMENSION section: between <div class="dimension-grid"> and </div> before Tab 3
html = html.replace(
    '        <div class="dimension-grid">\n',
    '<!-- DYNAMIC:DIMENSION_START -->\n        <div class="dimension-grid">\n'
)
html = html.replace(
    '        </div>\n    </div>\n\n    <!-- Tab 3: Price -->',
    '<!-- DYNAMIC:DIMENSION_END -->\n        </div>\n    </div>\n\n    <!-- Tab 3: Price -->'
)

# 3. SCENARIO section: between <div class="scenario-grid"> and </div> before Tab 5
html = html.replace(
    '        <div class="scenario-grid">\n',
    '<!-- DYNAMIC:SCENARIO_START -->\n        <div class="scenario-grid">\n'
)
html = html.replace(
    '        </div>\n    </div>\n\n    <!-- Tab 5: Summary -->',
    '<!-- DYNAMIC:SCENARIO_END -->\n        </div>\n    </div>\n\n    <!-- Tab 5: Summary -->'
)

with open(TARGET, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Template created at: {TARGET}")
print(f"File size: {os.path.getsize(TARGET) / 1024:.0f}KB")
print("\nMarkers added:")
print("  - DYNAMIC:RANKING_START / DYNAMIC:RANKING_END")
print("  - DYNAMIC:DIMENSION_START / DYNAMIC:DIMENSION_END")
print("  - DYNAMIC:SCENARIO_START / DYNAMIC:SCENARIO_END")

#!/usr/bin/env python3
"""
Merge visualization methods from visualizer_new_methods.py into visualizer.py
Fixed to handle proper Python indentation
"""

# Read original visualizer.py (first 834 lines)
with open('analytics/services/visualizer.py', 'r') as f:
    original_lines = f.readlines()[:834]

# Read new methods
with open('analytics/services/visualizer_new_methods.py', 'r') as f:
    new_methods = f.readlines()

# Skip header comments in new file (until first def)
methods_start = 0
for i, line in enumerate(new_methods):
    if line.strip().startswith('def '):
        methods_start = i
        break

# Process lines: add indentation for class methods
indented_methods = []
for line in new_methods[methods_start:]:
    # Function definitions start at column 0, need to be at column 4
    # Function content at column 4+ needs to be at column 8+
    if not line.strip():  # Empty line
        indented_methods.append('\n')
    else:
        # Add 4 spaces to every non-empty line
        indented_methods.append('    ' + line)

# Combine
combined = original_lines + indented_methods

# Write back
with open('analytics/services/visualizer.py', 'w') as f:
    f.writelines(combined)

print("✅ Successfully merged visualization methods into visualizer.py")
print(f"Total lines: {len(combined)} ({len(original_lines)} original + {len(indented_methods)} new)")

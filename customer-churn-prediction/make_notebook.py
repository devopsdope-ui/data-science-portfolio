"""Convert churn_analysis.py (# %% cells) into an executed Jupyter notebook."""
import re, nbformat
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell
from nbconvert.preprocessors import ExecutePreprocessor

src = open("churn_analysis.py").read()
nb = new_notebook()
for chunk in re.split(r"^# %%", src, flags=re.M)[1:]:
    if chunk.startswith(" [markdown]"):
        lines = chunk.split("\n")[1:]
        nb.cells.append(new_markdown_cell("\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in lines).strip()))
    else:
        nb.cells.append(new_code_cell(chunk.strip()))
ExecutePreprocessor(timeout=600, kernel_name="python3").preprocess(nb, {"metadata": {"path": "."}})
nbformat.write(nb, "churn_prediction.ipynb")

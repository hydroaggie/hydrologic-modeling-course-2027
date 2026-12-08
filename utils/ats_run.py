"""Run ATS from a Jupyter notebook.

This mirrors the ParFlow workflow (load a run, change a parameter, run it in
its own folder, plot the results), using ATS XML input files.

Typical use in a notebook::

    import ats_run
    base = ats_run.load("column.xml")             # read the baseline input
    ats_run.run_ats(base, "runs/baseline")        # run it

    low_k = ats_run.load("column.xml")
    ats_run.set_param(low_k, ["permeability", "value"], 1e-13)
    ats_run.run_ats(low_k, "runs/low_K")

    vis = ats_xdmf.VisFile("runs/low_K", output_time_unit="d")

Parameters are found by a *path*: a list of names, from an outer list down to
the parameter itself.  The names do not need to be direct parents of each
other, but the path must match exactly one parameter in the file.  For
example ``["permeability", "value"]`` finds the ``value`` inside the
``permeability`` evaluator.  Use ``show_param`` to check a path before
changing it.
"""

import copy
import os
import shutil
import subprocess
import time

from amanzi_xml.utils import io, search
from amanzi_xml.utils import errors as xml_errors

# File written in every run folder made by run_ats.  run_ats only deletes a
# folder that contains this marker, so it never removes a folder it did not
# create.
_MARKER = ".ats_run"


def load(xml_file):
    """Read an ATS input file and return it as an editable object.

    Relative file paths inside the input (such as a mesh file
    ``../data/hillslope.exo``) are made absolute, so the input still works
    when it is run in a different folder.
    """
    xml = io.fromFile(xml_file)
    src_dir = os.path.dirname(os.path.abspath(xml_file))
    for p in xml.iter("Parameter"):
        if p.get("type") != "string":
            continue
        value = p.get("value")
        if not value or os.path.isabs(value):
            continue
        candidate = os.path.normpath(os.path.join(src_dir, value))
        if os.path.isfile(candidate):
            p.setValue(candidate)
    return xml


def copy_input(xml):
    """Return an independent copy of a loaded input, to change without
    affecting the original."""
    return copy.deepcopy(xml)


def _find(xml, path):
    if isinstance(path, str):
        path = [path]
    try:
        return search.find_path(xml, list(path))
    except xml_errors.MissingXMLError:
        raise KeyError(f"No parameter matches the path {path}.  Check the "
                       "spelling against the XML file.") from None
    except xml_errors.NonUniqueXMLError:
        raise KeyError(f"More than one parameter matches the path {path}.  "
                       "Add an outer list name to the start of the path to "
                       "make it unique.") from None


def _fmt(value):
    if isinstance(value, list):
        return "[" + ", ".join(_fmt(v) for v in value) + "]"
    try:
        return f"{float(value):g}"
    except (TypeError, ValueError):
        return str(value)


def get_param(xml, path):
    """Return the value of the parameter at ``path``."""
    value = _find(xml, path).getValue()
    if isinstance(value, list):
        return [_to_number(v) for v in value]
    return _to_number(value)


def _to_number(value):
    if isinstance(value, (bool, int)):
        return value
    try:
        return float(value)
    except (TypeError, ValueError):
        return value


def show_param(xml, path):
    """Print the value of the parameter at ``path``."""
    print(f"{' > '.join([path] if isinstance(path, str) else path)} = "
          f"{_fmt(_find(xml, path).getValue())}")


def set_param(xml, path, value):
    """Set the parameter at ``path`` to ``value`` and print the change.

    For array parameters (such as ``y values``) give a list.
    """
    param = _find(xml, path)
    old = param.getValue()
    param.setValue(value)
    print(f"{' > '.join([path] if isinstance(path, str) else path)}: "
          f"{_fmt(old)} -> {_fmt(param.getValue())}")


def run_ats(xml, run_dir, np=1, overwrite=True, log_name="out.log"):
    """Write ``xml`` into ``run_dir`` and run ATS there.

    Parameters
    ----------
    xml : the input, from ``load``
    run_dir : folder for this run's input and output
    np : number of MPI processes.  Keep 1 for 1D column problems, which
        ATS cannot split across processes.
    overwrite : if the folder already holds an earlier run, delete it first
    log_name : file that ATS screen output is written to

    Returns the run folder.  Raises RuntimeError if ATS fails.
    """
    run_dir = os.path.abspath(run_dir)
    if os.path.exists(run_dir):
        if not os.path.isfile(os.path.join(run_dir, _MARKER)):
            raise RuntimeError(f"{run_dir} exists and was not made by run_ats.  "
                               "Choose another folder name.")
        if not overwrite:
            raise RuntimeError(f"{run_dir} already has a run.  Use another "
                               "folder name or overwrite=True.")
        shutil.rmtree(run_dir)
    os.makedirs(run_dir)
    open(os.path.join(run_dir, _MARKER), "w").close()

    io.toFile(xml, os.path.join(run_dir, "input.xml"))

    cmd = ["ats", "--xml_file=input.xml"]
    if np > 1:
        cmd = ["mpiexec", "-n", str(np)] + cmd

    log_file = os.path.join(run_dir, log_name)
    print(f"Running ATS in {os.path.relpath(run_dir)} ...", flush=True)
    start = time.time()
    with open(log_file, "w") as log:
        result = subprocess.run(cmd, cwd=run_dir, stdout=log,
                                stderr=subprocess.STDOUT)
    elapsed = time.time() - start

    if result.returncode != 0:
        with open(log_file) as log:
            tail = "".join(log.readlines()[-20:])
        raise RuntimeError(f"ATS failed (exit code {result.returncode}) after "
                           f"{elapsed:.0f} s.  Last lines of {log_file}:\n{tail}")
    print(f"Done in {elapsed:.0f} s.  Screen output is in "
          f"{os.path.relpath(log_file)}")
    return run_dir

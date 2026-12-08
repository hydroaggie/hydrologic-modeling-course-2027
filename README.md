# hydrologic-modeling-course-2027

Course repo for CEE 5450/6450 Hydrologic Modeling

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/hydroaggie/hydrologic-modeling-course-2027)

## Running the course in GitHub Codespaces

A Codespace is a computer in the cloud that runs VS Code in your web browser.
This repository's Codespace comes with ATS (the Advanced Terrestrial
Simulator), Jupyter, and the Python packages used in class already installed,
so you do not need to install anything on your own computer.  All you need is
a GitHub account and a web browser (Chrome, Edge or Firefox work best).

### 1. Launch a Codespace

1. Sign in to GitHub.
2. Click the **Open in GitHub Codespaces** button above.  Or, on this
   repository's GitHub page, click the green **Code** button, open the
   **Codespaces** tab, and click **Create codespace on main**.
3. Leave the defaults and click **Create codespace**.
4. Wait a few minutes for it to start.  After the first launch, reopening the
   same Codespace takes under a minute.

When it is ready you will see VS Code in your browser, with the course files
in the **Explorer** panel on the left and a terminal at the bottom.

### 2. Run ATS and notebooks

- To use a notebook, open the `.ipynb` file, click **Select Kernel** in the
  top right, and choose **Python (ATS)**.
- The example notebooks run ATS themselves, using the helper in
  [`utils/ats_run.py`](utils/ats_run.py): load an input file, change a
  parameter, run ATS in its own folder under `runs/`, and plot the results.

  ```python
  import ats_run
  model = ats_run.load("column.xml")
  ats_run.set_param(model, ["permeability", "value"], 1e-13)
  ats_run.run_ats(model, "runs/low_K")
  ```

  Git ignores the `runs/` folders.
- You can also run ATS in the terminal with `ats --xml_file=my_input.xml`, or
  in parallel with `mpiexec -n 4 ats --xml_file=my_input.xml`.

### 3. Where to put your work

- **Do your work in the `my_work` folder.**  Git ignores everything in it, so
  your files never get mixed up with the course materials.
- Treat the other course files as read-only.  To work on a course notebook,
  copy it into `my_work` first: right-click it, choose **Copy**, then
  right-click `my_work` and choose **Paste**.

To get course materials posted after you made your Codespace, open a terminal
(**Terminal > New Terminal** from the menu) and run:

```bash
cd /workspaces/hydrologic-modeling-course-2027 && git pull
```

### 4. Saving your work and stopping the Codespace

- **Your files stay in your Codespace** between sessions, but only there.
  To keep a copy, right-click a file or folder (such as `my_work`) in the
  **Explorer** panel and choose **Download...**.
- **Stop the Codespace when you are done.**  Free GitHub accounts include a
  limited number of Codespace hours each month (students with the
  [GitHub Student Developer Pack](https://education.github.com/pack) get
  more), and this Codespace uses a 4-core machine.  A Codespace stops by
  itself after 30 minutes without activity, but stopping it yourself saves
  hours: go to [github.com/codespaces](https://github.com/codespaces), click
  **...** next to your Codespace, and choose **Stop codespace**.
- **To come back**, go to [github.com/codespaces](https://github.com/codespaces)
  and click your Codespace's name.  Do not create a new one each time: a new
  Codespace does not have your files.
- GitHub deletes a Codespace that has not been used for 30 days, along with
  any files in it you have not downloaded.

### What is installed

- ATS 1.6.0 (with geochemistry, PFLOTRAN and CrunchTope), on the `PATH` as
  `ats`, with MPICH (`mpiexec`)
- Conda Python (`/opt/conda`) with Jupyter, `numpy`, `scipy`, `pandas`,
  `geopandas`, `xarray`, `h5py`, `netCDF4`, `matplotlib`, `modvis`,
  `amanzi_xml`, `ats_input_spec`, and the ATS analysis utilities
  (`ats_xdmf`, `parse_ats`, ...)

The setup is in [`.devcontainer/`](.devcontainer/).  It uses the Docker image
`pshuai/modeling-course:ats-1.6.0` (amd64 and arm64), a copy of the ATS short
course image `metsi/ats-short-course:2025-ats-latest`.  To run the same
environment on your own computer with Docker:

```bash
docker run -it --rm -p 8888:8888 -v "$PWD":/home/ats_sc_user/work pshuai/modeling-course:ats-1.6.0
```

then open http://localhost:8888 in a browser.

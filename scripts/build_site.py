"""Build the static BandGraph website.

Renders every dataset in data/*.txt to an interactive ipysigma HTML page and
fills the dropdown of site/index.html with the available datasets.

Usage:
    uv run python scripts/build_site.py --out _site
"""
import argparse
import html
import shutil
from pathlib import Path

from ipysigma import Sigma

from bandgraph import create_graph, load_data

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
TEMPLATE = ROOT / "site" / "index.html"
DEFAULT_PAGE = "jazz"

# Display names for the dropdown. Datasets not listed here get a name derived
# from the file name (snake_case -> Title case).
DISPLAY_NAMES = {
    "british_heavy_metal": "British Heavy Metal",
    "british_progressive_rock": "British Progressive Rock",
    "catalan_extreme_metal": "Catalan Extreme Metal",
    "extremoduro": "Extremoduro and related artists",
    "jazz": "Jazz",
    "neofolk": "Neofolk",
    "norwegian_black_metal": "Norwegian Black Metal",
    "nueva_cancion_latinoamericana": "Nueva Canción Latinoamericana",
    "rock_radical_vasco": "Rock Radical Vasco",
    "spanish_heavy_metal": "Spanish Heavy Metal",
    "spanish_rap": "Spanish Rap",
    "valencian": "Valencian music scene",
}

# Arguments for the Sigma graph
SIGMA_ARGS = {
    "node_color": "type",
    "edge_color": "type",
    "label_density": 10,
    "node_border_color_from": "node",
    "start_layout": 2,
    "hide_info_panel": True,
    "background_color": "rgb(255, 255, 255)",
}


def display_name(name: str) -> str:
    return DISPLAY_NAMES.get(name, name.replace("_", " ").capitalize())


def build_graph_page(datafile: Path, outfile: Path, show_colls: bool = True) -> None:
    graph = create_graph(load_data(str(datafile)), coll=show_colls)
    # Same as Sigma.write_html(..., fullscreen=True), but closing the widget
    # afterwards: ipywidgets embeds the state of every live widget, so otherwise
    # each page would also contain all the graphs rendered before it.
    sig = Sigma(
        graph,
        node_size=graph.degree,
        height=None,
        raw_height="calc(100vh - 16px)",
        **SIGMA_ARGS,
    )
    sig.to_html(str(outfile))
    sig.close()


def build_index(names: list[str], outfile: Path) -> None:
    options = "\n".join(
        f'        <option value="{name}"{" selected" if name == DEFAULT_PAGE else ""}>'
        f"{html.escape(display_name(name))}</option>"
        for name in names
    )
    template = TEMPLATE.read_text(encoding="utf-8")
    outfile.write_text(template.replace("<!-- OPTIONS -->", options), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=ROOT / "_site", help="Output directory")
    args = parser.parse_args()

    out = args.out.resolve()
    if out.exists():
        shutil.rmtree(out)
    (out / "graphs").mkdir(parents=True)

    datafiles = sorted(DATA_DIR.glob("*.txt"))
    names = [f.stem for f in datafiles]
    if DEFAULT_PAGE not in names:
        raise SystemExit(f"Default page '{DEFAULT_PAGE}' not found in {DATA_DIR}")

    for datafile in datafiles:
        print(f"Rendering {datafile.stem}")
        build_graph_page(datafile, out / "graphs" / f"{datafile.stem}.html")

    build_index(names, out / "index.html")
    print(f"Site written to {out}")


if __name__ == "__main__":
    main()

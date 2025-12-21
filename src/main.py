"""CLI interface for counter benchmarking and analysis."""

from pathlib import Path
from typing import Annotated

import typer
from src.benchmark import (
    BenchmarkResult,
    run_multiple_benchmarks,
    save_results_csv,
    save_results_json,
)
from src.counters.exact import ExactCounter
from src.counters.probability import ProbabilityCounter
from src.counters.space_saving import SpaceSavingCounter
from src.data import load_data
from src.plots import generate_all_plots

app = typer.Typer(help="Counter benchmarking and analysis tool")


@app.command()
def count(
    file: Annotated[str, typer.Argument(help="Input CSV file path")],
    iterations: Annotated[
        int, typer.Option("--iterations", "-i", help="Number of iterations")
    ] = 10,
    top_k: Annotated[
        str,
        typer.Option(
            "--top-k",
            "-k",
            help="Comma-separated list of K values for Space-Saving (e.g., '5,10,15,20')",
        ),
    ] = "5,10,15,20",
    output: Annotated[
        Path, typer.Option("--output", "-o", help="Output directory for results")
    ] = "results",
):
    """Run multiple benchmark iterations for statistical analysis."""
    output.mkdir(parents=True, exist_ok=True)

    # Load data
    print(f"Loading data from {file}...")
    items = load_data(file)
    print(f"Loaded {len(items)} items")

    # Parse top-k values
    k_values = [int(k.strip()) for k in top_k.split(",")]

    # Run exact counter first (for comparison)
    print("\nRunning exact counter...")
    exact_counter = ExactCounter()
    for item in items:
        exact_counter.update(item)
    exact_counts = exact_counter.get_all_counts()
    print(f"Exact counter found {len(exact_counts)} unique items")

    all_results: list[BenchmarkResult] = []

    # Run probability counter multiple times
    print(f"\nRunning probability counter ({iterations} iterations)...")
    prob_results = run_multiple_benchmarks(
        counter_class=ProbabilityCounter,
        items=items,
        counter_type="probability",
        iterations=iterations,
        exact_counter=exact_counter,
    )
    all_results.extend(prob_results)
    print("Completed probability counter benchmarks")

    # Run Space-Saving counters for different k values
    for k in k_values:
        print(f"\nRunning Space-Saving counter with k={k} ({iterations} iterations)...")
        ss_results = run_multiple_benchmarks(
            counter_class=SpaceSavingCounter,
            items=items,
            counter_type=f"space_saving_k{k}",
            iterations=iterations,
            exact_counter=exact_counter,
            top_k=k,
            k=k,
        )
        all_results.extend(ss_results)
        print(f"Completed Space-Saving (k={k}) benchmarks")

    # Save results
    json_path = output / "benchmark_results.json"
    csv_path = output / "benchmark_results.csv"

    save_results_json(all_results, json_path)
    save_results_csv(all_results, csv_path)

    print("\nBenchmark results saved to:")
    print(f"  JSON: {json_path}")
    print(f"  CSV: {csv_path}")
    print(f"\nTotal benchmark runs: {len(all_results)}")


@app.command()
def plot(
    results: Annotated[Path, typer.Argument(help="Path to benchmark results JSON")],
    output: Annotated[
        Path, typer.Option("--output", "-o", help="Output directory for plots")
    ] = "plots",
    format: Annotated[
        str,
        typer.Option(
            "--format",
            "-f",
            help="Plot format (png, pdf, svg)",
        ),
    ] = "pdf",
):
    print(f"Generating plots from {results}...")
    generate_all_plots(results, output, plot_format=format)
    print(f"Plots saved to {output}")


if __name__ == "__main__":
    app()

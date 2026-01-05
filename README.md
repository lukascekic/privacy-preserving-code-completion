# Privacy-Utility Trade-off in AI Code Completion

This project investigates the trade-off between developer privacy and utility in AI code assistants. It measures how different code obfuscation techniques impact the quality of completions from language models of varying sizes.

## Key Findings

The primary finding is that the trade-off between privacy and utility is highly model-dependent. **The larger `CodeGen-350M` model was found to be significantly more sensitive to the removal of semantic context than the smaller `TinyStarCoder` model.**

While the larger model performs better with full context, its performance collapses more dramatically under high obfuscation. This suggests that for privacy-sensitive applications, simply using the largest model may not be the most robust strategy.

### Results Summary

| Model | Obfuscation | Privacy (Lev.) | CodeBLEU | Pass@1 Rate |
|---|---|---|---|---|
| **CodeGen-350M** | None | 0.007 | 0.249 | 20% |
| | Low | 0.007 | 0.249 | 20% |
| | Medium | 0.785 | 0.141 | 0% |
| | High | 0.855 | 0.132 | 0% |
| **TinyStarCoder** | None | 0.007 | 0.204 | 10% |
| | Low | 0.007 | 0.222 | 0% |
| | Medium | 0.785 | 0.193 | 0% |
| | High | 0.855 | 0.166 | 0% |

## Installation

1.  **Clone the repository**
    ```bash
    git clone https://github.com/lukascekic/privacy-preserving-code-completion
    cd privacy-preserving-code-completion
    ```

2.  **Create a virtual environment (recommended)**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

### Running the Experiment

The entire experiment, from data loading to final analysis, is contained within the main Jupyter Notebook.

```bash
jupyter notebook notebooks/privacy_utility_tradeoff.ipynb
```

### Running Tests

To verify the correctness of the individual components, run the test suite:

```bash
pytest
```
"""Core orchestration logic for running prompts over data."""

import logging
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from tqdm import tqdm

from llm_batch_runner.config import AppConfig
from llm_batch_runner.data_loader import DataLoader
from llm_batch_runner.llm_client import LLMClient, create_llm_client
from llm_batch_runner.prompts import PromptDefinition
from llm_batch_runner.templates import TemplateRenderer
from llm_batch_runner.types import OutputRow

logger = logging.getLogger(__name__)


class BatchRunner:
    """Orchestrates running LLM prompts over data."""

    def __init__(self, config: AppConfig):
        """Initialize the batch runner with configuration."""
        self.config = config
        self.llm_client = create_llm_client(
            provider=config.llm_config.provider,
            api_key=config.llm_config.api_key,
            base_url=config.llm_config.base_url,
            timeout=config.llm_config.timeout,
        )
        self.template_renderer = TemplateRenderer()

    def run(
        self,
        prompt: PromptDefinition,
        input_file: Path,
        output_file: Path,
        use_rich: bool = True,
    ) -> List[OutputRow]:
        """Run the prompt over all rows in the input file."""
        logger.info(f"Loading data from {input_file}")
        data_iterator = DataLoader.load(input_file)
        rows = list(data_iterator)
        total_rows = len(rows)

        logger.info(f"Processing {total_rows} rows with prompt '{prompt.id}'")

        results: List[OutputRow] = []
        progress_bar = None

        if use_rich:
            progress = Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TextColumn("({task.completed}/{task.total})"),
                TimeElapsedColumn(),
            )
            progress.start()
            task = progress.add_task("Processing rows...", total=total_rows)
        else:
            progress_bar = tqdm(total=total_rows, desc="Processing rows")

        try:
            for idx, row in enumerate(rows):
                try:
                    result = self._process_row(prompt, row, idx)
                    results.append(result)

                    if use_rich:
                        progress.update(task, advance=1)
                    else:
                        progress_bar.update(1)

                except Exception as e:
                    logger.error(f"Error processing row {idx}: {e}")
                    error_result = self._create_error_result(row, idx, str(e), prompt.id)
                    results.append(error_result)

                    if use_rich:
                        progress.update(task, advance=1)
                    else:
                        progress_bar.update(1)

        finally:
            if use_rich:
                progress.stop()
            else:
                progress_bar.close()

        logger.info(f"Saving results to {output_file}")
        output_file.parent.mkdir(parents=True, exist_ok=True)
        DataLoader.save(output_file, results)

        return results

    def _process_row(
        self, prompt: PromptDefinition, row: Dict[str, Any], row_index: int
    ) -> OutputRow:
        """Process a single row with retry logic."""
        # Render templates
        system_prompt, user_prompt = self.template_renderer.render_prompt(
            prompt.system_prompt,
            prompt.user_prompt_template,
            row,
        )

        # Call LLM with retries
        last_error = None
        for attempt in range(self.config.max_retries):
            try:
                response = self.llm_client.call(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    model=prompt.model,
                    temperature=prompt.temperature,
                    max_tokens=prompt.max_tokens,
                )

                # Build result row
                result: OutputRow = {
                    **row,  # Include original row data
                    "llm_response": response.content,
                    "llm_model": response.model,
                    "llm_usage": response.usage or {},
                    "llm_metadata": response.metadata,
                    "row_index": row_index,
                    "prompt_id": prompt.id,
                }

                return result

            except Exception as e:
                last_error = e
                logger.warning(
                    f"Attempt {attempt + 1}/{self.config.max_retries} failed for row {row_index}: {e}"
                )
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.retry_delay * (attempt + 1))

        # All retries failed
        raise Exception(f"Failed after {self.config.max_retries} attempts: {last_error}")

    def _create_error_result(
        self, row: Dict[str, Any], row_index: int, error_message: str, prompt_id: str
    ) -> OutputRow:
        """Create a result row for an error case."""
        return {
            **row,
            "llm_response": "",
            "llm_error": error_message,
            "row_index": row_index,
            "prompt_id": prompt_id,
        }


#!/usr/bin/env python3
"""
AgentKit CLI: Command-line interface for VACP
"""

import click
import json
import os
from pathlib import Path
from web3 import Web3
from eth_account import Account
from .client import VACPClient
from .agent_runner import AgentRunner
from .challenge_handler import ChallengeHandler


@click.group()
def cli():
    """AgentKit: VACP Development Toolkit"""
    pass


@cli.command()
@click.argument('project_name')
@click.option('--task', default='text-classification', help='Task type')
@click.option('--model', default='distilbert-base-uncased-finetuned-sst-2-english', 
              help='HuggingFace model name')
def init(project_name, task, model):
    """Initialize a new AI agent project"""
    project_path = Path(project_name)
    
    if project_path.exists():
        click.echo(f"Error: Directory {project_name} already exists")
        return
    
    project_path.mkdir()
    
    # Create project structure
    (project_path / "logic.py").write_text(f'''"""
AI Agent Logic for {project_name}
"""

def predict(input_text: str) -> dict:
    """
    Predict label for input text
    
    Args:
        input_text: Input text to classify
        
    Returns:
        Dictionary with 'label' and 'score'
    """
    # TODO: Implement your AI logic here
    return {{"label": "POSITIVE", "score": 0.95}}
''')
    
    (project_path / "config.json").write_text(json.dumps({
        "task_type": task,
        "model_name": model,
        "network": "local",
        "rpc_url": "http://localhost:8545",
        "registry_address": "",
        "judge_address": ""
    }, indent=2))
    
    click.echo(f"✓ Created project: {project_name}")
    click.echo(f"✓ Task type: {task}")
    click.echo(f"✓ Model: {model}")


@cli.command()
@click.option('--project', required=True, help='Project directory')
@click.option('--network', default='local', help='Network')
@click.option('--stake', default='0.1', help='Stake amount in ETH')
@click.option('--private-key', envvar='PRIVATE_KEY', help='Private key')
def deploy(project, network, stake, private_key):
    """Deploy an AI agent task to VACP"""
    if not private_key:
        click.echo("Error: Private key required")
        return
    
    project_path = Path(project)
    config = json.loads((project_path / "config.json").read_text())
    
    rpc_url = config.get("rpc_url", "http://localhost:8545")
    registry_address = config.get("registry_address")
    judge_address = config.get("judge_address")
    
    if not registry_address or not judge_address:
        click.echo("Error: Contract addresses not configured")
        return
    
    client = VACPClient(rpc_url, registry_address, judge_address, private_key)
    agent_runner = AgentRunner(config.get("model_name"))
    
    task_definition = {
        "task_type": config.get("task_type", "text-classification"),
        "model": config.get("model_name"),
        "input": ""
    }
    task_hash = agent_runner.compute_task_hash(task_definition)
    
    stake_wei = Web3.to_wei(float(stake), 'ether')
    click.echo(f"Registering task with stake: {stake} ETH...")
    
    try:
        task_id = client.register_task(task_hash, stake_wei)
        click.echo(f"✓ Task registered! Task ID: {task_id}")
        
        config["task_id"] = task_id
        (project_path / "config.json").write_text(json.dumps(config, indent=2))
        
    except Exception as e:
        click.echo(f"Error: {e}")


@cli.command()
@click.option('--project', required=True, help='Project directory')
@click.option('--input', required=True, help='Input text')
@click.option('--private-key', envvar='PRIVATE_KEY', help='Private key')
def run(project, input, private_key):
    """Run an AI task"""
    if not private_key:
        click.echo("Error: Private key required")
        return
    
    project_path = Path(project)
    config = json.loads((project_path / "config.json").read_text())
    
    rpc_url = config.get("rpc_url", "http://localhost:8545")
    client = VACPClient(
        rpc_url,
        config["registry_address"],
        config["judge_address"],
        private_key
    )
    
    agent_runner = AgentRunner(config.get("model_name"))
    
    click.echo(f"Running task on input: {input}")
    result = agent_runner.run(input)
    
    click.echo(f"Result: {json.dumps(result, indent=2)}")
    
    if "task_id" in config:
        result_hash = agent_runner.compute_result_hash(result)
        click.echo(f"Submitting result...")
        tx_hash = client.submit_result(config["task_id"], result_hash)
        click.echo(f"✓ Result submitted! TX: {tx_hash}")


if __name__ == '__main__':
    cli()


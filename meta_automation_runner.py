#!/usr/bin/env python3
"""
Meta Automation AI System - Unified Runner

Consolidated entry point for all 11 layers of the Meta Automation AI system.
Provides a single interface to run any layer or combination of layers.
"""

import argparse
import sys
import logging
import json
from pathlib import Path
from typing import Dict, List, Any, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MetaAutomationRunner:
    """Unified runner for all Meta Automation AI layers."""
    
    def __init__(self):
        self.available_layers = {
            6: "Autonomous Experiment Loop",
            7: "Emergent Insight Engine", 
            8: "Strategic Meta-Synthesis",
            9: "Meta-Architectural Evolution",
            10: "Meta-Cognitive Governance",
            11: "Continuous Self-Improvement & Stress-Testing"
        }
        self.config = self._load_unified_config()
    
    def _load_unified_config(self) -> Dict[str, Any]:
        """Load the unified configuration file."""
        try:
            with open('meta_automation_config.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning("Unified config not found, using defaults")
            return {}
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return {}
    
    def _load_layer_config(self, layer_name: str) -> Dict[str, Any]:
        """Load configuration for a specific layer."""
        return self.config.get('layer_configs', {}).get(layer_name, {})
        
    def run_layer(self, layer_id: int, args: Dict[str, Any]) -> bool:
        """Run a specific layer with given arguments."""
        try:
            if layer_id == 6:
                return self._run_layer6(args)
            elif layer_id == 7:
                return self._run_layer7(args)
            elif layer_id == 8:
                return self._run_layer8(args)
            elif layer_id == 9:
                return self._run_layer9(args)
            elif layer_id == 10:
                return self._run_layer10(args)
            elif layer_id == 11:
                return self._run_layer11(args)
            else:
                logger.error(f"Layer {layer_id} not supported")
                return False
        except Exception as e:
            logger.error(f"Error running Layer {layer_id}: {e}")
            return False
    
    def _run_layer6(self, args: Dict[str, Any]) -> bool:
        """Run Layer 6: Autonomous Experiment Loop."""
        try:
            import subprocess
            cmd = ['python3', 'layer6_runner.py']
            if args.get('config'):
                cmd.extend(['--config', args['config']])
            if args.get('mode'):
                cmd.extend(['--mode', args['mode']])
            if args.get('dry_run'):
                cmd.append('--dry-run')
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logger.error(f"Layer 6 failed: {result.stderr}")
                return False
            return True
        except Exception as e:
            logger.error(f"Layer 6 not available: {e}")
            return False
    
    def _run_layer7(self, args: Dict[str, Any]) -> bool:
        """Run Layer 7: Emergent Insight Engine."""
        try:
            import subprocess
            cmd = ['python3', 'layer7_runner.py']
            if args.get('config'):
                cmd.extend(['--config', args['config']])
            if args.get('mode'):
                cmd.extend(['--mode', args['mode']])
            if args.get('dry_run'):
                cmd.append('--dry-run')
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logger.error(f"Layer 7 failed: {result.stderr}")
                return False
            return True
        except Exception as e:
            logger.error(f"Layer 7 not available: {e}")
            return False
    
    def _run_layer8(self, args: Dict[str, Any]) -> bool:
        """Run Layer 8: Strategic Meta-Synthesis."""
        try:
            from strategy.strategy_interface import StrategyInterface
            config = self._load_layer_config('layer8')
            interface = StrategyInterface(config)
            result = interface.run_strategy_cycle(dry_run=args.get('dry_run', False))
            return result.get('success', False)
        except Exception as e:
            logger.error(f"Layer 8 not available: {e}")
            return False
    
    def _run_layer9(self, args: Dict[str, Any]) -> bool:
        """Run Layer 9: Meta-Architectural Evolution."""
        try:
            from meta_arch.layer9_interface import Layer9Interface
            config = self._load_layer_config('layer9')
            interface = Layer9Interface(config)
            result = interface.run_evolution_cycle(dry_run=args.get('dry_run', False))
            return result.get('success', False)
        except Exception as e:
            logger.error(f"Layer 9 not available: {e}")
            return False
    
    def _run_layer10(self, args: Dict[str, Any]) -> bool:
        """Run Layer 10: Meta-Cognitive Governance."""
        try:
            from governance.layer10_interface import Layer10Interface
            config = self._load_layer_config('layer10')
            interface = Layer10Interface(config)
            result = interface.run_governance_cycle(dry_run=args.get('dry_run', False))
            return result.get('success', False)
        except Exception as e:
            logger.error(f"Layer 10 not available: {e}")
            return False
    
    def _run_layer11(self, args: Dict[str, Any]) -> bool:
        """Run Layer 11: Continuous Self-Improvement & Stress-Testing."""
        try:
            from self_improvement.layer11_interface import Layer11Interface
            config = self._load_layer_config('layer11')
            interface = Layer11Interface(config)
            
            action = args.get('action', 'run_cycle')
            if action == 'run_cycle':
                result = interface.run_improvement_cycle(dry_run=args.get('dry_run', False))
            elif action == 'get_health':
                result = interface.get_system_health_report()
            elif action == 'stress_test':
                result = interface.execute_stress_tests(['load', 'conflict', 'violation'])
            else:
                result = interface.run_improvement_cycle(dry_run=args.get('dry_run', False))
            
            return result.get('success', True)  # Health reports always succeed
        except Exception as e:
            logger.error(f"Layer 11 not available: {e}")
            return False
    
    def run_full_system(self, args: Dict[str, Any]) -> bool:
        """Run the complete Meta Automation AI system."""
        logger.info("Starting Meta Automation AI System - Full Stack")
        
        # Run layers in sequence with proper dependencies
        layers_to_run = [6, 7, 8, 9, 10, 11]
        
        for layer_id in layers_to_run:
            logger.info(f"Starting Layer {layer_id}: {self.available_layers[layer_id]}")
            
            # Add layer-specific arguments
            layer_args = args.copy()
            layer_args['layer_id'] = layer_id
            
            success = self.run_layer(layer_id, layer_args)
            if not success:
                logger.error(f"Layer {layer_id} failed, stopping system")
                return False
            
            logger.info(f"Layer {layer_id} completed successfully")
        
        logger.info("Meta Automation AI System - Full Stack completed successfully")
        return True
    
    def run_layer_sequence(self, layer_ids: List[int], args: Dict[str, Any]) -> bool:
        """Run a specific sequence of layers."""
        logger.info(f"Starting Layer Sequence: {layer_ids}")
        
        for layer_id in layer_ids:
            if layer_id not in self.available_layers:
                logger.error(f"Layer {layer_id} not supported")
                return False
            
            logger.info(f"Starting Layer {layer_id}: {self.available_layers[layer_id]}")
            
            layer_args = args.copy()
            layer_args['layer_id'] = layer_id
            
            success = self.run_layer(layer_id, layer_args)
            if not success:
                logger.error(f"Layer {layer_id} failed, stopping sequence")
                return False
        
        logger.info("Layer sequence completed successfully")
        return True
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get the status of all layers."""
        status = {
            'available_layers': self.available_layers,
            'system_health': 'operational',
            'total_layers': len(self.available_layers)
        }
        return status


def main():
    """Main entry point for the unified Meta Automation AI runner."""
    parser = argparse.ArgumentParser(
        description="Meta Automation AI System - Unified Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run full system
  python meta_automation_runner.py --full-system
  
  # Run specific layer
  python meta_automation_runner.py --layer 11 --action run_cycle
  
  # Run layer sequence
  python meta_automation_runner.py --layers 6,7,8
  
  # Run with custom config
  python meta_automation_runner.py --layer 10 --config layer10_config.json
  
  # Get system status
  python meta_automation_runner.py --status
        """
    )
    
    # Main operation modes
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--full-system', action='store_true',
                      help='Run the complete Meta Automation AI system')
    group.add_argument('--layer', type=int, choices=[6, 7, 8, 9, 10, 11],
                      help='Run a specific layer')
    group.add_argument('--layers', type=str,
                      help='Run specific layers (comma-separated, e.g., "6,7,8")')
    group.add_argument('--status', action='store_true',
                      help='Get system status')
    
    # Layer-specific arguments
    parser.add_argument('--action', type=str,
                       help='Action to perform (layer-specific)')
    parser.add_argument('--config', type=str,
                       help='Configuration file path')
    parser.add_argument('--mode', type=str, default='auto',
                       choices=['observer', 'advisory', 'auto'],
                       help='Operation mode')
    parser.add_argument('--dry-run', action='store_true',
                       help='Run in dry-run mode')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize runner
    runner = MetaAutomationRunner()
    
    # Handle status request
    if args.status:
        status = runner.get_system_status()
        print(json.dumps(status, indent=2))
        return 0
    
    # Prepare arguments
    run_args = {
        'action': args.action,
        'config': args.config,
        'mode': args.mode,
        'dry_run': args.dry_run,
        'verbose': args.verbose
    }
    
    # Execute based on mode
    success = False
    
    if args.full_system:
        success = runner.run_full_system(run_args)
    elif args.layer:
        success = runner.run_layer(args.layer, run_args)
    elif args.layers:
        try:
            layer_ids = [int(x.strip()) for x in args.layers.split(',')]
            success = runner.run_layer_sequence(layer_ids, run_args)
        except ValueError:
            logger.error("Invalid layer IDs format. Use comma-separated integers (e.g., '6,7,8')")
            return 1
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())

"""
Unit tests for Layer 11 ImprovementGenerator
"""

import unittest
from unittest.mock import Mock, patch
from self_improvement.improvement_generator import ImprovementGenerator, ImprovementProposal, ProposalType


class TestImprovementGenerator(unittest.TestCase):
    """Test cases for ImprovementGenerator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'improvement_config': {
                'max_proposals_per_cycle': 5,
                'pareto_optimization': True,
                'require_governance_approval': True,
                'mcda_weights': {
                    'performance_gain': 0.3,
                    'risk': 0.25,
                    'coherence_impact': 0.25,
                    'complexity': 0.2
                }
            }
        }
        self.generator = ImprovementGenerator(self.config)
    
    def test_initialization(self):
        """Test ImprovementGenerator initialization."""
        self.assertEqual(self.generator.max_proposals, 5)
        self.assertTrue(self.generator.improvement_config.get('pareto_optimization', False))
        self.assertEqual(self.generator.mcda_weights['performance_gain'], 0.3)
    
    def test_generate_proposals_empty_performance_summary(self):
        """Test proposal generation with empty performance summary."""
        performance_summary = {'layers': {}}
        proposals = self.generator.generate_proposals(performance_summary)
        self.assertEqual(len(proposals), 0)
    
    def test_generate_proposals_with_anomalies(self):
        """Test proposal generation with anomalies."""
        performance_summary = {
            'layers': {
                'layer_5': {
                    'anomalies': [{
                        'metric': 'processing_time',
                        'value': 5.0,
                        'mean': 2.0,
                        'z_score': 3.0,
                        'severity': 'high'
                    }],
                    'plateaus': [],
                    'current_metrics': {}
                }
            }
        }
        
        proposals = self.generator.generate_proposals(performance_summary)
        self.assertGreater(len(proposals), 0)
        
        # Check that anomaly fix proposal was generated
        anomaly_proposals = [p for p in proposals if p.proposal_type == ProposalType.PARAMETER_TUNING]
        self.assertGreater(len(anomaly_proposals), 0)
    
    def test_generate_proposals_with_plateaus(self):
        """Test proposal generation with plateaus."""
        performance_summary = {
            'layers': {
                'layer_7': {
                    'anomalies': [],
                    'plateaus': [{
                        'metric': 'success_rate',
                        'mean_value': 0.75,
                        'plateau_duration': 15
                    }],
                    'current_metrics': {}
                }
            }
        }
        
        proposals = self.generator.generate_proposals(performance_summary)
        self.assertGreater(len(proposals), 0)
        
        # Check that plateau break proposal was generated
        plateau_proposals = [p for p in proposals if p.proposal_type == ProposalType.STRATEGY_REFINEMENT]
        self.assertGreater(len(plateau_proposals), 0)
    
    def test_generate_proposals_with_low_performance(self):
        """Test proposal generation with low performance metrics."""
        performance_summary = {
            'layers': {
                'layer_6': {
                    'anomalies': [],
                    'plateaus': [],
                    'current_metrics': {
                        'success_rate': 0.6,  # Low success rate
                        'avg_processing_time': 3.0  # High processing time
                    }
                }
            }
        }
        
        proposals = self.generator.generate_proposals(performance_summary)
        self.assertGreater(len(proposals), 0)
        
        # Check that performance boost proposal was generated
        performance_proposals = [p for p in proposals if p.proposal_type in [ProposalType.PARAMETER_TUNING, ProposalType.ARCHITECTURAL_OPTIMIZATION]]
        self.assertGreater(len(performance_proposals), 0)
    
    def test_create_anomaly_fix_proposal_processing_time(self):
        """Test creation of processing time anomaly fix proposal."""
        anomaly = {
            'metric': 'processing_time',
            'value': 5.0,
            'mean': 2.0,
            'severity': 'high'
        }
        
        proposal = self.generator._create_anomaly_fix_proposal(5, anomaly)
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal.proposal_type, ProposalType.PARAMETER_TUNING)
        self.assertEqual(proposal.target_layer, 5)
        self.assertIn('parameter', proposal.proposal_data)
        self.assertGreater(proposal.performance_gain, 0)
    
    def test_create_anomaly_fix_proposal_success_rate(self):
        """Test creation of success rate anomaly fix proposal."""
        anomaly = {
            'metric': 'success_rate',
            'value': 0.3,
            'mean': 0.8,
            'severity': 'high'
        }
        
        proposal = self.generator._create_anomaly_fix_proposal(6, anomaly)
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal.proposal_type, ProposalType.STRATEGY_REFINEMENT)
        self.assertEqual(proposal.target_layer, 6)
        self.assertIn('strategy_type', proposal.proposal_data)
    
    def test_create_plateau_break_proposal_success_rate(self):
        """Test creation of success rate plateau break proposal."""
        plateau = {
            'metric': 'success_rate',
            'mean_value': 0.75,
            'plateau_duration': 12
        }
        
        proposal = self.generator._create_plateau_break_proposal(7, plateau)
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal.proposal_type, ProposalType.STRATEGY_REFINEMENT)
        self.assertEqual(proposal.target_layer, 7)
        self.assertIn('strategy_type', proposal.proposal_data)
    
    def test_create_plateau_break_proposal_coherence(self):
        """Test creation of coherence plateau break proposal."""
        plateau = {
            'metric': 'avg_coherence_score',
            'mean_value': 0.7,
            'plateau_duration': 15
        }
        
        proposal = self.generator._create_plateau_break_proposal(8, plateau)
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal.proposal_type, ProposalType.COHERENCE_IMPROVEMENT)
        self.assertEqual(proposal.target_layer, 8)
        self.assertIn('coherence_type', proposal.proposal_data)
    
    def test_create_performance_boost_proposal_low_success_rate(self):
        """Test creation of performance boost proposal for low success rate."""
        metrics = {'success_rate': 0.6}
        
        proposal = self.generator._create_performance_boost_proposal(6, metrics)
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal.proposal_type, ProposalType.PARAMETER_TUNING)
        self.assertEqual(proposal.target_layer, 6)
        self.assertIn('parameter', proposal.proposal_data)
    
    def test_create_performance_boost_proposal_high_processing_time(self):
        """Test creation of performance boost proposal for high processing time."""
        metrics = {'avg_processing_time': 3.0}
        
        proposal = self.generator._create_performance_boost_proposal(7, metrics)
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal.proposal_type, ProposalType.ARCHITECTURAL_OPTIMIZATION)
        self.assertEqual(proposal.target_layer, 7)
        self.assertIn('optimization_type', proposal.proposal_data)
    
    def test_generate_layer5_proposals(self):
        """Test Layer 5 specific proposal generation."""
        layer_data = {
            'current_metrics': {
                'anomaly_detection_rate': 0.3
            }
        }
        
        proposals = self.generator._generate_layer5_proposals(layer_data)
        self.assertGreater(len(proposals), 0)
        
        # Check for anomaly detection optimization proposal
        anomaly_proposals = [p for p in proposals if 'parameter' in p.proposal_data]
        self.assertGreater(len(anomaly_proposals), 0)
    
    def test_generate_layer6_proposals(self):
        """Test Layer 6 specific proposal generation."""
        layer_data = {'current_metrics': {}}
        
        proposals = self.generator._generate_layer6_proposals(layer_data)
        self.assertGreater(len(proposals), 0)
        
        # Check for diversity boost proposal
        diversity_proposals = [p for p in proposals if 'strategy_type' in p.proposal_data]
        self.assertGreater(len(diversity_proposals), 0)
    
    def test_generate_layer7_proposals(self):
        """Test Layer 7 specific proposal generation."""
        layer_data = {'current_metrics': {}}
        
        proposals = self.generator._generate_layer7_proposals(layer_data)
        self.assertGreater(len(proposals), 0)
        
        # Check for pattern mining optimization proposal
        pattern_proposals = [p for p in proposals if 'optimization_type' in p.proposal_data]
        self.assertGreater(len(pattern_proposals), 0)
    
    def test_generate_layer8_proposals(self):
        """Test Layer 8 specific proposal generation."""
        layer_data = {'current_metrics': {}}
        
        proposals = self.generator._generate_layer8_proposals(layer_data)
        self.assertGreater(len(proposals), 0)
        
        # Check for strategy synthesis improvement proposal
        synthesis_proposals = [p for p in proposals if 'strategy_type' in p.proposal_data]
        self.assertGreater(len(synthesis_proposals), 0)
    
    def test_generate_layer9_proposals(self):
        """Test Layer 9 specific proposal generation."""
        layer_data = {'current_metrics': {}}
        
        proposals = self.generator._generate_layer9_proposals(layer_data)
        self.assertGreater(len(proposals), 0)
        
        # Check for architectural evolution optimization proposal
        evolution_proposals = [p for p in proposals if 'optimization_type' in p.proposal_data]
        self.assertGreater(len(evolution_proposals), 0)
    
    def test_generate_layer10_proposals(self):
        """Test Layer 10 specific proposal generation."""
        layer_data = {'current_metrics': {}}
        
        proposals = self.generator._generate_layer10_proposals(layer_data)
        self.assertGreater(len(proposals), 0)
        
        # Check for governance threshold optimization proposal
        governance_proposals = [p for p in proposals if 'adjustment_type' in p.proposal_data]
        self.assertGreater(len(governance_proposals), 0)
    
    def test_pareto_optimization(self):
        """Test Pareto optimization of proposals."""
        # Create test proposals
        proposals = [
            ImprovementProposal(
                proposal_type=ProposalType.PARAMETER_TUNING,
                target_layer=5,
                proposal_data={},
                rationale="Test proposal 1",
                expected_outcome="Test outcome 1",
                performance_gain=0.8,
                risk_score=0.2,
                coherence_impact=0.3,
                complexity=0.4,
                confidence=0.9,
                dependencies=[],
                implementation_steps=[]
            ),
            ImprovementProposal(
                proposal_type=ProposalType.ARCHITECTURAL_OPTIMIZATION,
                target_layer=9,
                proposal_data={},
                rationale="Test proposal 2",
                expected_outcome="Test outcome 2",
                performance_gain=0.6,
                risk_score=0.7,
                coherence_impact=0.2,
                complexity=0.8,
                confidence=0.6,
                dependencies=[],
                implementation_steps=[]
            )
        ]
        
        pareto_proposals = self.generator._pareto_optimize_proposals(proposals)
        
        # Should return non-dominated proposals
        self.assertLessEqual(len(pareto_proposals), len(proposals))
        self.assertGreaterEqual(len(pareto_proposals), 1)
    
    def test_calculate_mcda_score(self):
        """Test MCDA score calculation."""
        proposal = ImprovementProposal(
            proposal_type=ProposalType.PARAMETER_TUNING,
            target_layer=5,
            proposal_data={},
            rationale="Test proposal",
            expected_outcome="Test outcome",
            performance_gain=0.8,
            risk_score=0.2,
            coherence_impact=0.3,
            complexity=0.4,
            confidence=0.9,
            dependencies=[],
            implementation_steps=[]
        )
        
        score = self.generator._calculate_mcda_score(proposal)
        self.assertIsInstance(score, float)
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)
    
    def test_export_proposals(self):
        """Test proposal export functionality."""
        proposals = [
            ImprovementProposal(
                proposal_type=ProposalType.PARAMETER_TUNING,
                target_layer=5,
                proposal_data={'test': 'data'},
                rationale="Test proposal",
                expected_outcome="Test outcome",
                performance_gain=0.8,
                risk_score=0.2,
                coherence_impact=0.3,
                complexity=0.4,
                confidence=0.9,
                dependencies=[],
                implementation_steps=[]
            )
        ]
        
        json_export = self.generator.export_proposals(proposals, format='json')
        str_export = self.generator.export_proposals(proposals, format='text')
        
        self.assertIsInstance(json_export, str)
        self.assertIsInstance(str_export, str)
        
        # Test JSON parsing
        import json
        parsed_json = json.loads(json_export)
        self.assertEqual(len(parsed_json), 1)
        self.assertEqual(parsed_json[0]['proposal_type'], 'parameter_tuning')
    
    def test_error_handling_in_proposal_generation(self):
        """Test error handling in proposal generation."""
        # Test with invalid performance summary
        invalid_summary = {'layers': {'layer_5': None}}
        
        # Should not raise exception
        proposals = self.generator.generate_proposals(invalid_summary)
        self.assertIsInstance(proposals, list)
    
    def test_max_proposals_limit(self):
        """Test that max proposals limit is respected."""
        # Create performance summary that would generate many proposals
        performance_summary = {
            'layers': {
                f'layer_{i}': {
                    'anomalies': [{'metric': 'processing_time', 'value': 5.0, 'mean': 2.0, 'z_score': 3.0, 'severity': 'high'}],
                    'plateaus': [{'metric': 'success_rate', 'mean_value': 0.75, 'plateau_duration': 15}],
                    'current_metrics': {'success_rate': 0.6}
                }
                for i in range(6, 11)  # Layers 6-10
            }
        }
        
        proposals = self.generator.generate_proposals(performance_summary)
        self.assertLessEqual(len(proposals), self.generator.max_proposals)


if __name__ == '__main__':
    unittest.main()

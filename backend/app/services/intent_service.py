import logging
import re
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class IntentService:
    def __init__(self):
        self.intent_patterns = {
            "docker_help": [
                r"docker",
                r"container",
                r"image",
                r"dockerfile",
                r"docker compose"
            ],
            "kubernetes_help": [
                r"kubernetes",
                r"k8s",
                r"kubectl",
                r"pod",
                r"service",
                r"deployment",
                r"helm"
            ],
            "deployment_error": [
                r"deployment.*fail",
                r"deploy.*error",
                r"pipeline.*fail",
                r"build.*error",
                r"ci/cd",
                r"jenkins"
            ],
            "log_analysis": [
                r"log",
                r"error.*log",
                r"analyze.*log",
                r"check.*log",
                r"debug.*log"
            ],
            "git_help": [
                r"git",
                r"commit",
                r"branch",
                r"merge",
                r"pull.*request"
            ],
            "linux_help": [
                r"linux",
                r"ubuntu",
                r"centos",
                r"system.*monitor",
                r"performance"
            ],
            "cloud_help": [
                r"aws",
                r"azure",
                r"gcp",
                r"cloud",
                r"ec2",
                r"s3"
            ],
            "network_help": [
                r"network",
                r"connection",
                r"port",
                r"firewall",
                r"dns"
            ],
            "security_help": [
                r"security",
                r"ssl",
                r"tls",
                r"authentication",
                r"authorization"
            ],
            "performance_help": [
                r"performance",
                r"slow",
                r"optimize",
                r"scale",
                r"load"
            ]
        }
        
        self.compiled_patterns = {
            intent: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
            for intent, patterns in self.intent_patterns.items()
        }
    
    async def detect_intent(self, message: str) -> str:
        """Detect the primary intent from a message"""
        try:
            message_lower = message.lower()
            intent_scores = {}
            
            # Score each intent based on pattern matches
            for intent, patterns in self.compiled_patterns.items():
                score = 0
                for pattern in patterns:
                    matches = pattern.findall(message)
                    score += len(matches)
                
                # Boost score for exact keyword matches
                keywords = self.intent_patterns[intent]
                for keyword in keywords:
                    if keyword in message_lower:
                        score += 2
                
                intent_scores[intent] = score
            
            # Get the intent with highest score
            if intent_scores:
                best_intent = max(intent_scores, key=intent_scores.get)
                if intent_scores[best_intent] > 0:
                    return best_intent
            
            return "general_help"
            
        except Exception as e:
            logger.error(f"Error detecting intent: {e}")
            return "general_help"
    
    async def get_intent_confidence(self, message: str, intent: str) -> float:
        """Get confidence score for intent detection"""
        try:
            patterns = self.compiled_patterns.get(intent, [])
            matches = 0
            total_patterns = len(patterns)
            
            if total_patterns == 0:
                return 0.0
            
            for pattern in patterns:
                if pattern.search(message):
                    matches += 1
            
            confidence = matches / total_patterns
            return min(confidence, 1.0)
            
        except Exception as e:
            logger.error(f"Error calculating intent confidence: {e}")
            return 0.0
    
    async def extract_entities(self, message: str) -> Dict[str, List[str]]:
        """Extract entities from the message"""
        entities = {
            "technologies": [],
            "commands": [],
            "error_types": [],
            "file_types": []
        }
        
        # Technology patterns
        tech_patterns = {
            "docker": r"docker",
            "kubernetes": r"kubernetes|k8s",
            "git": r"git",
            "jenkins": r"jenkins",
            "aws": r"aws",
            "azure": r"azure",
            "nginx": r"nginx",
            "apache": r"apache"
        }
        
        for tech, pattern in tech_patterns.items():
            if re.search(pattern, message, re.IGNORECASE):
                entities["technologies"].append(tech)
        
        # Command patterns
        command_patterns = [
            r"docker\s+\w+",
            r"kubectl\s+\w+",
            r"git\s+\w+",
            r"npm\s+\w+",
            r"pip\s+\w+"
        ]
        
        for pattern in command_patterns:
            matches = re.findall(pattern, message, re.IGNORECASE)
            entities["commands"].extend(matches)
        
        # Error type patterns
        error_patterns = [
            r"timeout",
            r"connection.*refused",
            r"permission.*denied",
            r"file.*not.*found",
            r"command.*not.*found",
            r"access.*denied"
        ]
        
        for pattern in error_patterns:
            if re.search(pattern, message, re.IGNORECASE):
                entities["error_types"].append(pattern)
        
        # File type patterns
        file_patterns = [
            r"\.yaml",
            r"\.yml",
            r"\.json",
            r"\.log",
            r"\.conf",
            r"\.cfg"
        ]
        
        for pattern in file_patterns:
            if re.search(pattern, message, re.IGNORECASE):
                entities["file_types"].append(pattern)
        
        return entities
    
    async def get_follow_up_questions(self, intent: str) -> List[str]:
        """Get follow-up questions based on intent"""
        follow_up_questions = {
            "docker_help": [
                "What specific Docker issue are you experiencing?",
                "Are you working with containers or images?",
                "Can you share the error message you're seeing?"
            ],
            "kubernetes_help": [
                "What Kubernetes resource are you having trouble with?",
                "Are you using minikube, EKS, GKE, or another platform?",
                "Can you describe the symptoms of the issue?"
            ],
            "deployment_error": [
                "Which CI/CD platform are you using?",
                "At what stage is the deployment failing?",
                "Can you share the pipeline logs?"
            ],
            "log_analysis": [
                "Can you paste the log content for analysis?",
                "What application or service is generating these logs?",
                "Are you seeing any specific error patterns?"
            ],
            "git_help": [
                "What Git operation are you trying to perform?",
                "Are you dealing with merge conflicts?",
                "Can you describe your current Git workflow?"
            ]
        }
        
        return follow_up_questions.get(intent, [
            "Can you provide more details about your issue?",
            "What error messages are you seeing?",
            "What have you tried so far?"
        ])

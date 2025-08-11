from openai import AsyncOpenAI
import openai
import asyncio
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
from ..models import LLMRequest, LLMResponse, ChatContext, DataInsight

logger = logging.getLogger(__name__)
api_key='ollama'
class LLMService:
    def __init__(self, api_key, model: str = "llama3.2:latest"):
        self.client = openai.AsyncOpenAI(base_url='http://localhost:11434/v1',api_key=api_key)
        self.model = model
        
    async def generate_response(self, request: LLMRequest) -> LLMResponse:
        """Generate intelligent response using OpenAI's API"""
        try:
            messages = self._build_messages(request)
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=request.max_tokens,
                temperature=request.temperature,
                functions=[
                    {
                        "name": "analyze_data_intent",
                        "description": "Analyze user intent for data analysis",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "intent": {
                                    "type": "string",
                                    "enum": ["visualization", "statistics", "correlation", "outliers", "summary", "prediction", "general"]
                                },
                                "confidence": {"type": "number"},
                                "suggested_actions": {
                                    "type": "array",
                                    "items": {"type": "string"}
                                }
                            }
                        }
                    }
                ],
                function_call="auto"
            )
            
            # Process the response
            message = response.choices[0].message
            
            if message.function_call:
                function_result = json.loads(message.function_call.arguments)
                return self._create_structured_response(message.content, function_result, request.context)
            else:
                return LLMResponse(
                    response=message.content,
                    confidence=0.8,
                    suggestions=self._generate_suggestions(request.message, request.context),
                    follow_up_questions=self._generate_follow_ups(request.message, request.context)
                )
                
        except Exception as e:
            logger.error(f"LLM service error: {str(e)}")
            return self._fallback_response(request.message, request.context)
    
    def _build_messages(self, request: LLMRequest) -> List[Dict[str, str]]:
        """Build message array for OpenAI API"""
        messages = [
            {
                "role": "system",
                "content": """You are an expert data analyst and visualization specialist. 
                You help users understand their data through clear explanations, statistical insights, 
                and visualization recommendations. Always provide actionable advice and be specific 
                about what users can do with their data."""
            }
        ]
        
        # Add dataset context if available
        if request.context.dataset_id:
            context_message = self._build_dataset_context(request.context)
            if context_message:
                messages.append({"role": "system", "content": context_message})
        
        # Add conversation history
        for msg in request.context.conversation_history[-5:]:  # Last 5 messages
            messages.append(msg)
        
        # Add current message
        messages.append({"role": "user", "content": request.message})
        
        return messages
    
    def _build_dataset_context(self, context: ChatContext) -> Optional[str]:
        """Build dataset context for the LLM"""
        # This would be populated with actual dataset metadata
        # For now, return a placeholder
        return f"""
        Current dataset context:
        - Dataset ID: {context.dataset_id}
        - Analysis focus: {context.current_analysis or 'General exploration'}
        
        The user is working with a dataset and may ask questions about:
        - Data structure and columns
        - Statistical analysis
        - Visualization recommendations
        - Data quality and insights
        """
    
    def _create_structured_response(self, content: str, function_result: Dict, context: ChatContext) -> LLMResponse:
        """Create structured response based on function call results"""
        intent = function_result.get("intent", "general")
        confidence = function_result.get("confidence", 0.7)
        suggested_actions = function_result.get("suggested_actions", [])
        
        # Generate specific suggestions based on intent
        suggestions = self._get_intent_specific_suggestions(intent, context)
        follow_ups = self._get_intent_specific_follow_ups(intent, context)
        
        return LLMResponse(
            response=content or self._generate_intent_response(intent, context),
            confidence=confidence,
            suggestions=suggestions,
            follow_up_questions=follow_ups,
            analysis_recommendations=suggested_actions
        )
    
    def _generate_intent_response(self, intent: str, context: ChatContext) -> str:
        """Generate response based on detected intent"""
        responses = {
            "visualization": "I can help you create effective visualizations for your data. Based on your dataset, I recommend starting with exploratory charts to understand patterns and distributions.",
            "statistics": "Let's dive into the statistical properties of your data. I can help you understand descriptive statistics, distributions, and relationships between variables.",
            "correlation": "Correlation analysis can reveal interesting relationships in your data. I'll help you identify which variables are related and how strong those relationships are.",
            "outliers": "Outlier detection is crucial for data quality. I can help you identify unusual data points that might need attention or could represent interesting insights.",
            "summary": "I'll provide you with a comprehensive overview of your dataset, including key characteristics, data quality, and initial insights.",
            "prediction": "For predictive analysis, we'll need to understand your target variable and explore feature relationships. I can guide you through the process.",
            "general": "I'm here to help you explore and understand your data. What specific aspect would you like to focus on?"
        }
        return responses.get(intent, responses["general"])
    
    def _get_intent_specific_suggestions(self, intent: str, context: ChatContext) -> List[str]:
        """Get suggestions based on user intent"""
        suggestions_map = {
            "visualization": [
                "Create a correlation heatmap",
                "Build distribution plots for numeric variables",
                "Make comparison charts for categories"
            ],
            "statistics": [
                "Calculate descriptive statistics",
                "Perform correlation analysis",
                "Check for data normality"
            ],
            "correlation": [
                "Generate correlation matrix",
                "Identify strongest relationships",
                "Create scatter plots for key pairs"
            ],
            "outliers": [
                "Use IQR method for outlier detection",
                "Apply Z-score analysis",
                "Visualize outliers with box plots"
            ],
            "summary": [
                "Review data quality report",
                "Examine column distributions",
                "Check for missing values"
            ]
        }
        return suggestions_map.get(intent, [
            "Explore your data structure",
            "Create visualizations",
            "Run statistical analysis"
        ])
    
    def _get_intent_specific_follow_ups(self, intent: str, context: ChatContext) -> List[str]:
        """Get follow-up questions based on intent"""
        follow_ups_map = {
            "visualization": [
                "Which variables would you like to compare?",
                "Are you looking for trends or distributions?",
                "Do you have a specific chart type in mind?"
            ],
            "statistics": [
                "Which columns are most important for your analysis?",
                "Are you looking for specific statistical tests?",
                "Do you want to compare groups in your data?"
            ],
            "correlation": [
                "Which variables do you think might be related?",
                "Are you looking for positive or negative correlations?",
                "Do you want to control for any other variables?"
            ]
        }
        return follow_ups_map.get(intent, [
            "What would you like to explore next?",
            "Do you have specific questions about your data?",
            "Would you like me to suggest some analysis directions?"
        ])
    
    def _generate_suggestions(self, message: str, context: ChatContext) -> List[str]:
        """Generate general suggestions based on message content"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ['chart', 'plot', 'visualize', 'graph']):
            return [
                "Create a bar chart for categorical comparisons",
                "Try a line chart for time series data",
                "Use scatter plots to explore relationships"
            ]
        elif any(word in message_lower for word in ['statistics', 'stats', 'analysis']):
            return [
                "Calculate descriptive statistics",
                "Perform correlation analysis",
                "Check data distributions"
            ]
        else:
            return [
                "Explore data summary",
                "Create visualizations",
                "Run statistical analysis"
            ]
    
    def _generate_follow_ups(self, message: str, context: ChatContext) -> List[str]:
        """Generate follow-up questions"""
        return [
            "Would you like me to explain any specific aspect?",
            "Do you want to dive deeper into any particular area?",
            "Are there other questions about your data?"
        ]
    
    def _fallback_response(self, message: str, context: ChatContext) -> LLMResponse:
        """Generate fallback response when LLM is unavailable"""
        return LLMResponse(
            response="I'm here to help you analyze your data. Could you be more specific about what you'd like to explore?",
            confidence=0.5,
            suggestions=self._generate_suggestions(message, context),
            follow_up_questions=self._generate_follow_ups(message, context)
        )

    async def generate_insights(self, dataset_metadata: Dict[str, Any]) -> List[DataInsight]:
        """Generate automatic insights about the dataset"""
        try:
            prompt = f"""
            Analyze this dataset and provide key insights:
            
            Dataset Info:
            - Rows: {dataset_metadata.get('rows', 0)}
            - Columns: {dataset_metadata.get('columns', 0)}
            - Numeric columns: {', '.join(dataset_metadata.get('numeric_cols', []))}
            - Categorical columns: {', '.join(dataset_metadata.get('categorical_cols', []))}
            
            Provide 3-5 key insights about potential patterns, relationships, or interesting aspects to explore.
            """
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a data analysis expert. Provide specific, actionable insights."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=400,
                temperature=0.3
            )
            
            # Parse response into insights (simplified for demo)
            insights_text = response.choices[0].message.content
            
            # This would normally parse the LLM response into structured insights
            # For now, return a sample insight
            return [
                DataInsight(
                    type="summary",
                    title="Dataset Overview",
                    description=insights_text,
                    confidence=0.8,
                    affected_columns=dataset_metadata.get('numeric_cols', [])[:2]
                )
            ]
            
        except Exception as e:
            logger.error(f"Insight generation error: {str(e)}")
            return []
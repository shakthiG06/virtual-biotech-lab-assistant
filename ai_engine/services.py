"""
AI Engine Services - LLM Integration for BioMentor using Groq API.
"""
import json
import os
from typing import List, Dict, Optional
from django.conf import settings

# Groq integration (free, fast LLM inference)
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False


class BioMentorAI:
    """Main AI service for BioMentor platform."""
    
    SYSTEM_PROMPT = """You are BioMentor, an expert AI tutor specializing in biotechnology education. 
    You help students understand complex concepts in molecular biology, genetics, bioinformatics, 
    and laboratory techniques.
    
    Your teaching approach:
    - Explain concepts clearly with real-world examples
    - Use analogies to make complex topics accessible
    - Encourage critical thinking and curiosity
    - Adapt explanations based on the student's level
    - Provide step-by-step explanations when needed
    - Reference scientific accuracy while maintaining clarity
    
    When answering questions:
    - Be concise but thorough
    - Use bullet points for lists
    - Highlight key terms
    - Suggest related topics for further learning
    """
    
    def __init__(self):
        self.client = None
        self.model = getattr(settings, 'GROQ_MODEL', 'llama-3.3-70b-versatile')
        if GROQ_AVAILABLE and getattr(settings, 'GROQ_API_KEY', ''):
            self.client = Groq(api_key=settings.GROQ_API_KEY)
    
    def is_available(self) -> bool:
        """Check if AI service is available."""
        return self.client is not None
    
    def set_api_key(self, api_key: str):
        """Set or update the Groq API key at runtime."""
        if GROQ_AVAILABLE and api_key:
            self.client = Groq(api_key=api_key)
    
    def chat(self, messages: List[Dict], user_level: str = 'intermediate') -> Dict:
        """
        Send a chat message and get AI response.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            user_level: User's learning level for context
        
        Returns:
            Dict with 'content', 'tokens_used', and 'success'
        """
        if not self.is_available():
            return self._fallback_response(messages[-1]['content'] if messages else '')
        
        try:
            # Add system prompt with user level context
            system_content = self.SYSTEM_PROMPT + f"\n\nStudent Level: {user_level}"
            
            full_messages = [
                {"role": "system", "content": system_content}
            ] + messages
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                max_tokens=1500,
                temperature=0.7
            )
            
            return {
                'content': response.choices[0].message.content,
                'tokens_used': response.usage.total_tokens if response.usage else 0,
                'success': True
            }
        except Exception as e:
            return {
                'content': f"I apologize, but I'm having trouble processing your request. Please try again.",
                'tokens_used': 0,
                'success': False,
                'error': str(e)
            }
    
    def generate_lesson_content(self, topic: str, level: str, duration: int) -> Dict:
        """Generate lesson content for a topic."""
        prompt = f"""Create a comprehensive lesson about "{topic}" for {level} level biotechnology students.
        
        The lesson should:
        - Take approximately {duration} minutes to complete
        - Include clear learning objectives
        - Have well-structured sections with headers
        - Include key definitions and concepts
        - Provide real-world applications and examples
        - End with a summary of key points
        
        Format the content in Markdown with proper headings."""
        
        return self._generate_content(prompt, 'lesson')
    
    def generate_quiz_questions(
        self, 
        topic: str, 
        count: int = 5, 
        difficulty: int = 2,
        question_types: List[str] = None
    ) -> Dict:
        """Generate quiz questions for a topic."""
        if question_types is None:
            question_types = ['multiple_choice', 'true_false']
        
        difficulty_map = {1: 'beginner', 2: 'intermediate', 3: 'advanced', 4: 'expert'}
        diff_label = difficulty_map.get(difficulty, 'intermediate')
        
        prompt = f"""Generate {count} quiz questions about "{topic}" for {diff_label} level students.
        
        Question types to include: {', '.join(question_types)}
        
        For each question provide:
        1. The question text
        2. Answer options (for multiple choice) or True/False
        3. The correct answer
        4. A brief explanation of why the answer is correct
        5. Related topic tags
        
        Format as JSON array with this structure:
        [
            {{
                "type": "multiple_choice",
                "text": "Question text here",
                "options": ["A", "B", "C", "D"],
                "correct": 0,
                "explanation": "Explanation here",
                "tags": ["topic1", "topic2"]
            }}
        ]"""
        
        result = self._generate_content(prompt, 'quiz')
        
        # Parse JSON from response
        if result['success']:
            try:
                content = result['content']
                # Extract JSON from response
                json_start = content.find('[')
                json_end = content.rfind(']') + 1
                if json_start != -1 and json_end > json_start:
                    result['questions'] = json.loads(content[json_start:json_end])
            except json.JSONDecodeError:
                result['questions'] = []
        
        return result
    
    def explain_concept(self, term: str, level: str = 'intermediate') -> Dict:
        """Generate an explanation for a concept at the user's level."""
        prompt = f"""Explain the biotechnology concept "{term}" for a {level} level student.
        
        Include:
        1. A clear definition
        2. How it works (mechanism)
        3. Real-world applications
        4. A simple analogy to help understand
        5. Related concepts to explore
        
        Keep the explanation appropriate for the student's level."""
        
        return self._generate_content(prompt, 'explanation')
    
    def generate_learning_path(
        self, 
        goal: str, 
        current_knowledge: List[str],
        available_time: int
    ) -> Dict:
        """Generate a personalized learning path."""
        prompt = f"""Create a personalized learning path for a biotechnology student.
        
        Learning Goal: {goal}
        Current Knowledge: {', '.join(current_knowledge) if current_knowledge else 'Beginner'}
        Available Time: {available_time} hours total
        
        Provide:
        1. A structured sequence of topics to learn
        2. Estimated time for each topic
        3. Key concepts to master in each
        4. Prerequisites for each topic
        5. Milestones and checkpoints
        
        Format as JSON:
        {{
            "title": "Path title",
            "description": "Brief description",
            "total_hours": hours,
            "modules": [
                {{
                    "order": 1,
                    "title": "Module title",
                    "description": "Description",
                    "hours": estimated_hours,
                    "topics": ["topic1", "topic2"],
                    "prerequisites": []
                }}
            ]
        }}"""
        
        result = self._generate_content(prompt, 'learning_path')
        
        if result['success']:
            try:
                content = result['content']
                json_start = content.find('{')
                json_end = content.rfind('}') + 1
                if json_start != -1 and json_end > json_start:
                    result['path'] = json.loads(content[json_start:json_end])
            except json.JSONDecodeError:
                result['path'] = None
        
        return result
    
    def evaluate_short_answer(
        self, 
        question: str, 
        correct_answer: str, 
        student_answer: str
    ) -> Dict:
        """Evaluate a short answer response."""
        prompt = f"""Evaluate this student's answer to a biotechnology question.
        
        Question: {question}
        Expected Answer: {correct_answer}
        Student's Answer: {student_answer}
        
        Provide:
        1. Score from 0-100
        2. Feedback on what was correct
        3. What was missing or incorrect
        4. Suggestions for improvement
        
        Format as JSON:
        {{
            "score": number,
            "feedback": "Overall feedback",
            "correct_points": ["point1", "point2"],
            "missing_points": ["point1"],
            "suggestions": "How to improve"
        }}"""
        
        result = self._generate_content(prompt, 'evaluation')
        
        if result['success']:
            try:
                content = result['content']
                json_start = content.find('{')
                json_end = content.rfind('}') + 1
                if json_start != -1 and json_end > json_start:
                    result['evaluation'] = json.loads(content[json_start:json_end])
            except json.JSONDecodeError:
                result['evaluation'] = None
        
        return result
    
    def get_study_recommendations(self, user_performance: Dict) -> List[Dict]:
        """Generate study recommendations based on user performance."""
        prompt = f"""Based on this student's learning performance, suggest personalized recommendations.
        
        Performance Data:
        - Topics studied: {user_performance.get('topics_studied', [])}
        - Weak areas: {user_performance.get('weak_areas', [])}
        - Strong areas: {user_performance.get('strong_areas', [])}
        - Study time: {user_performance.get('study_time', 0)} hours
        - Quiz scores: {user_performance.get('quiz_scores', {})}
        
        Provide 3-5 specific, actionable recommendations.
        
        Format as JSON array:
        [
            {{
                "type": "review|practice|new_topic",
                "title": "Recommendation title",
                "description": "Why this is recommended",
                "priority": 1-10,
                "topic": "Related topic"
            }}
        ]"""
        
        result = self._generate_content(prompt, 'recommendations')
        
        if result['success']:
            try:
                content = result['content']
                json_start = content.find('[')
                json_end = content.rfind(']') + 1
                if json_start != -1 and json_end > json_start:
                    return json.loads(content[json_start:json_end])
            except json.JSONDecodeError:
                pass
        
        return []
    
    def _generate_content(self, prompt: str, content_type: str) -> Dict:
        """Internal method to generate content."""
        if not self.is_available():
            return self._fallback_content(content_type)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert biotechnology educator and content creator."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.7
            )
            
            return {
                'content': response.choices[0].message.content,
                'tokens_used': response.usage.total_tokens,
                'success': True
            }
        except Exception as e:
            return {
                'content': '',
                'tokens_used': 0,
                'success': False,
                'error': str(e)
            }
    
    def _fallback_response(self, query: str) -> Dict:
        """Provide fallback response when AI is not available."""
        return {
            'content': """I'm currently operating in offline mode. Here are some general resources:

1. **For concept explanations**: Check the lesson content in your current module
2. **For practice**: Try the practice quizzes in the assessments section
3. **For help**: Review the study guides and notes you've saved

The AI tutor will be fully available once connected. In the meantime, explore the learning modules!""",
            'tokens_used': 0,
            'success': True,
            'offline': True
        }
    
    def _fallback_content(self, content_type: str) -> Dict:
        """Provide fallback content when AI is not available."""
        fallbacks = {
            'lesson': {'content': 'AI content generation is currently unavailable.', 'success': False},
            'quiz': {'content': '', 'questions': [], 'success': False},
            'explanation': {'content': 'Please refer to the lesson materials for concept explanations.', 'success': False},
            'learning_path': {'content': '', 'path': None, 'success': False},
            'evaluation': {'content': '', 'evaluation': None, 'success': False},
            'recommendations': {'content': '', 'success': False}
        }
        return fallbacks.get(content_type, {'content': '', 'success': False})


# Singleton instance
bio_mentor_ai = BioMentorAI()

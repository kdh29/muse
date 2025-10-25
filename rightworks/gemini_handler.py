import google.generativeai as genai
from typing import List, Dict
import os
from prompts import SYSTEM_PROMPT, get_initial_analysis_prompt, get_conversation_context

class GeminiHandler:
    """Handles interactions with Google's Gemini API."""
    
    def __init__(self, api_key: str):
        """
        Initialize the Gemini handler.
        
        Args:
            api_key: Google AI API key
        """
        genai.configure(api_key=api_key)
        # Try 2.0 flash experimental first, fall back to 1.5 flash latest
        try:
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        except:
            self.model = genai.GenerativeModel('gemini-1.5-flash-latest')
    
    def get_initial_feedback(self, essay: str, rubric: str = None) -> str:
        """
        Get initial feedback on an essay.
        
        Args:
            essay: The student's essay text
            rubric: Optional rubric text
            
        Returns:
            AI-generated feedback
        """
        prompt = get_initial_analysis_prompt(essay, rubric)
        
        # Create chat with system instructions
        chat = self.model.start_chat(history=[])
        
        # Send system prompt and analysis request
        full_prompt = f"{SYSTEM_PROMPT}\n\n{prompt}"
        response = chat.send_message(full_prompt)
        
        return response.text
    
    def continue_conversation(self, 
                             user_message: str, 
                             conversation_history: List[Dict],
                             essay: str,
                             rubric: str = None) -> str:
        """
        Continue an ongoing conversation about the essay.
        
        Args:
            user_message: The user's current message
            conversation_history: List of previous messages (from database)
            essay: The essay being discussed
            rubric: Optional rubric
            
        Returns:
            AI response
        """
        # Build chat history for Gemini
        gemini_history = []
        
        # Add system context as first message
        context = get_conversation_context(essay, rubric)
        gemini_history.append({
            'role': 'user',
            'parts': [f"{SYSTEM_PROMPT}\n\n{context}"]
        })
        gemini_history.append({
            'role': 'model',
            'parts': ["I understand. I'll guide the student through questions and brief examples without rewriting their work."]
        })
        
        # Add conversation history
        for msg in conversation_history:
            role = 'model' if msg['role'] == 'assistant' else 'user'
            gemini_history.append({
                'role': role,
                'parts': [msg['content']]
            })
        
        # Create chat with history
        chat = self.model.start_chat(history=gemini_history)
        
        # Send new message
        response = chat.send_message(user_message)
        
        return response.text
    
    def validate_api_key(self) -> bool:
        """
        Validate that the API key is working.
        
        Returns:
            True if API key is valid, False otherwise
        """
        try:
            # Try a simple request
            response = self.model.generate_content("Hello")
            return True
        except Exception as e:
            print(f"API key validation failed: {str(e)}")
            return False
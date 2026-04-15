from youtube_transcript_api import YouTubeTranscriptApi
class Transcript : 
    
    def __init__(self):
        pass 
    
    def generate_transcript(self,video_id: str) : 
        try : 
            api = YouTubeTranscriptApi()
            transcript = api.fetch(video_id, languages=["en"])
            return " ".join([t.text for t in transcript])
            
        except Exception as e : 
            return str(e)
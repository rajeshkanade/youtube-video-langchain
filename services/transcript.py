from youtube_transcript_api import YouTubeTranscriptApi
class Transcript : 
    
    def __init__(self):
        pass 
    
    def generate_transcript(self,video_id: str) : 
        try : 
            api = YouTubeTranscriptApi()
            try : 
                
                transcript = api.fetch(video_id, languages=["en"])
                language = "english"
            except : 
                try : 
                    transcript = api.fetch(video_id,languages=['hi'])
                    language = "hindi"
                except : 
                    transcript = api.fetch(video_id)
                    language = "auto"
            
            text = " ".join([t.text for t in transcript])
            return {
                "transcript" : text,
                "language" : language
            }            
            
        except Exception as e : 
            return {
                "transcript" : None ,
                "language" : None,
                "error" : str(e)
            }
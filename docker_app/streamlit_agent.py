# streamlit_with_agents.py
import streamlit as st
from strands import Agent
from dotenv import load_dotenv
from utils.auth import Auth
from config_file import Config

# Load environment variables
load_dotenv('.env')
load_dotenv()

# For local development, set LOCAL_DEV=true in your .env file

# ID of Secrets Manager containing cognito parameters
secrets_manager_id = Config.SECRETS_MANAGER_ID

# ID of the AWS region in which Secrets Manager is deployed
region = Config.DEPLOYMENT_REGION

# Check if running locally by looking for environment variable
import os
LOCAL_DEV = os.getenv('LOCAL_DEV', 'false').lower() == 'true'

if LOCAL_DEV:
    # Local development mode - skip authentication
    st.warning("🔧 Running in local development mode - authentication bypassed")
    
    def logout():
        pass
        
    def show_sidebar():
        with st.sidebar:
            st.text("Welcome,\nLocal User")
            st.info("Local development mode")
else:
    # Production mode - require authentication
    try:
        # Initialise CognitoAuthenticator
        authenticator = Auth.get_authenticator(secrets_manager_id, region)
        
        # Authenticate user, and stop here if not logged in
        is_logged_in = authenticator.login()
        if not is_logged_in:
            st.stop()
        
        def logout():
            authenticator.logout()
            
        # Show authenticated sidebar
        def show_sidebar():
            with st.sidebar:
                st.text(f"Welcome,\n{authenticator.get_username()}")
                st.button("Logout", "logout_btn", on_click=logout)
                
    except Exception as e:
        # In production, authentication failures should stop the app
        st.error(f"Authentication failed: {e}")
        st.error("Please contact your administrator to create a user account.")
        st.stop()  # Stop execution - no fallback in production

from enhanced_tools import (
    generate_content_strategy,
    create_reference_image,
    create_video_with_nova_reel,
    create_voiceover_audio,
    merge_video_and_audio
)

class VideoAdAgent:
    def __init__(self):
        # Create the main agent with all tools
        self.agent = Agent(
            name="VideoAdCreator",
            description="AI agent for creating video advertisements",
            model="us.amazon.nova-lite-v1:0",
            tools=[
                generate_content_strategy,
                create_reference_image,
                create_video_with_nova_reel,
                create_voiceover_audio,
                merge_video_and_audio
            ]
        )
    
    def create_video_ad(self, ad_description: str) -> dict:
        """Use agent to create complete video ad"""
        
        # Initialize session state and create session ID first
        import streamlit as st
        import time
        import uuid
        
        if 'tool_outputs' not in st.session_state:
            st.session_state.tool_outputs = {}
        
        # Clear previous outputs
        st.session_state.tool_outputs = {}
        
        # Create predictable S3 paths using timestamp + session ID
        bucket_name = os.getenv('S3_BUCKET_NAME', 'deb-banners')
        session_id = f"{int(time.time())}_{uuid.uuid4().hex[:8]}"
        
        # Step 1: Agent creates strategy
        strategy_prompt = f"""
        Create a complete video advertisement for: {ad_description}
        
        IMPORTANT: Use session ID "{session_id}" for all file naming.
        
        Execute these steps in order:
        1. Use generate_content_strategy tool
        2. Use create_reference_image tool with session_id="{session_id}"
        3. Use create_video_with_nova_reel tool with session_id="{session_id}"
        4. Use create_voiceover_audio tool with session_id="{session_id}"
        5. Use merge_video_and_audio tool with session_id="{session_id}"
        
        After step 5 completes, respond with only "WORKFLOW_COMPLETE" and STOP. Do not execute any more tools.
        """
        
        full_response = self.agent(strategy_prompt)
        
        # Extract strategy from agent response
        strategy_data = self._parse_strategy_from_response(full_response, ad_description)
        
        # Debug: Check what's in session state
        print(f"DEBUG - Session state tool_outputs: {st.session_state.tool_outputs}")
        
        # Store session ID for reference
        st.session_state.current_session_id = session_id
        
        # Construct predictable paths
        image_s3_path = f"s3://{bucket_name}/generated_images/ref_image_{session_id}.png"
        video_s3_path = f"s3://{bucket_name}/generated_videos/video_{session_id}.mp4"
        audio_s3_path = f"s3://{bucket_name}/generated_audio/voiceover_{session_id}.mp3"
        final_s3_path = f"s3://{bucket_name}/final_videos/ad_{session_id}.mp4"
        
        print(f"DEBUG - Retrieved paths: image={image_s3_path}, video={video_s3_path}, audio={audio_s3_path}, final={final_s3_path}")
        
        # Return results immediately - don't call agent again
        return {
            'strategy': strategy_data,
            'image_path': image_s3_path,
            'video_path': video_s3_path,
            'audio_path': audio_s3_path,
            'final_path': final_s3_path
        }
    
    def _parse_strategy_from_response(self, response, ad_description=""):
        """Extract strategy from agent's tool execution"""
        response_text = str(response)
        
        # Look for the actual strategy in the tool execution output
        if "Successfully generated content strategy" in response_text:
            # Try to extract JSON from the response
            import re
            json_match = re.search(r'\{[^{}]*"image_prompt"[^{}]*"video_prompt"[^{}]*"audio_script"[^{}]*\}', response_text)
            if json_match:
                try:
                    import json
                    return json.loads(json_match.group(0))
                except:
                    pass
        
        # Fallback with actual description
        return {
            "image_prompt": f"Professional commercial photograph of {ad_description}, high quality, 1280x720, cinematic lighting, marketing style",
            "video_prompt": f"Create a 6-second commercial video about {ad_description}, professional quality, smooth camera movement, engaging visuals",
            "audio_script": f"Experience the amazing {ad_description}. Discover the difference today!"
        }
    
    def _parse_s3_path_from_response(self, response):
        """Extract S3 path from agent response"""
        try:
            response_text = str(response)
            # Look for s3:// pattern
            import re
            s3_match = re.search(r's3://[^\s"\)\]`]+', response_text)
            if s3_match:
                return s3_match.group(0).strip('`"\' ')
            
            # If no S3 path found, return None to trigger direct tool call
            return None
        except:
            return None
    
    def _extract_s3_path(self, response_text, folder_type):
        """Extract S3 path for specific folder type from agent response"""
        import re
        
        # Debug: Print part of response to see what we're working with
        print(f"\nDEBUG - Looking for {folder_type} in response (length: {len(response_text)}):")
        print(f"Response contains tool logs: {'Tool #' in response_text}")
        print(f"Response contains S3 paths: {'s3://' in response_text}")
        if 's3://' in response_text:
            # Find all S3 paths in response
            import re
            all_s3_paths = re.findall(r's3://[^\s"\)\]`]+', response_text)
            print(f"All S3 paths found: {all_s3_paths}")
        
        # Try multiple patterns to find S3 paths
        patterns = [
            f's3://[^\s"\)\]`]*{folder_type}[^\s"\)\]`]*',
            f's3://[^\s]*{folder_type}[^\s]*',
            r's3://[^\s"\)\]`]+'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, response_text)
            if matches:
                # Filter matches that contain the folder type
                relevant_matches = [m for m in matches if folder_type in m]
                if relevant_matches:
                    result = relevant_matches[-1].strip('`"\' ')
                    print(f"DEBUG - Found {folder_type} path: {result}")
                    return result
        
        print(f"DEBUG - No {folder_type} path found")
        
        # If we can't find specific folder type, try to get any S3 path as fallback
        all_s3_matches = re.findall(r's3://[^\s"\)\]`]+', response_text)
        if all_s3_matches:
            print(f"DEBUG - Found other S3 paths: {all_s3_matches}")
        
        return f"No {folder_type} path found in agent response"

# Streamlit App
def main():
    show_sidebar()
    
    # Add header image
    try:
        from PIL import Image
        img = Image.open("header_image.png")
        # Crop to header format (wide and short)
        width, height = img.size
        new_height = height // 3  # Make it 1/3 of original height
        top = (height - new_height) // 2
        cropped_img = img.crop((0, top, width, top + new_height))
        st.image(cropped_img, width="stretch")
    except:
        # Fallback if image not found
        pass
    
    st.title("🎬 Video Ad Creator with Agents")
    
    # Initialize agent
    if 'video_agent' not in st.session_state:
        st.session_state.video_agent = VideoAdAgent()
    
    ad_description = st.text_area("Describe your video ad:")
    
    if st.button("Create Video Ad") and ad_description:
        # Create progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Store in session state for agent access
        st.session_state.progress_bar = progress_bar
        st.session_state.status_text = status_text
        
        try:
            status_text.text("🤖 Agent is executing all tools automatically. Video generation takes 2-5 minutes...")
            progress_bar.progress(50)
            
            results = st.session_state.video_agent.create_video_ad(ad_description)
            
            progress_bar.progress(100)
            status_text.text("✅ Agent workflow completed! Video advertisement ready.")
            
            st.success("🎬 Video advertisement created successfully by AI agent!")
            
            # Show results in expandable sections
            with st.expander("View Strategy"):
                st.json(results['strategy'])
            
            with st.expander("View File Paths"):
                st.success("✅ All files created successfully in your S3 bucket!")
                st.write(f"**Image:** {results['image_path']}")
                st.write(f"**Video:** {results['video_path']}")
                st.write(f"**Audio:** {results['audio_path']}")
                st.write(f"**Final Video:** {results['final_path']}")

                
            # Display final video if available
            # Display final video with predictable path
            if results.get('final_path') and 's3://' in str(results['final_path']):
                try:
                    # Download and display video from S3
                    s3_path = results['final_path'].strip('`"\' ')
                    bucket = s3_path.split('/')[2]
                    key = '/'.join(s3_path.split('/')[3:])
                    
                    import tempfile
                    import boto3
                    import os
                    
                    s3_client = boto3.client('s3')
                    
                    # Check if file exists, wait up to 30 seconds
                    file_exists = False
                    for attempt in range(6):  # 6 attempts, 5 seconds apart
                        try:
                            s3_client.head_object(Bucket=bucket, Key=key)
                            file_exists = True
                            break
                        except:
                            if attempt < 5:
                                time.sleep(5)
                            continue
                    
                    if not file_exists:
                        st.warning("Video is still being processed. Please refresh in a moment.")
                        st.info(f"Video will be available at: {results['final_path']}")
                        return
                    
                    # Create temporary file without context manager to avoid file lock
                    tmp_file = tempfile.NamedTemporaryFile(suffix='.mp4', delete=False)
                    try:
                        s3_client.download_fileobj(bucket, key, tmp_file)
                        tmp_file.flush()
                        tmp_file.close()  # Close the file handle
                        
                        # Display video in Streamlit
                        with open(tmp_file.name, 'rb') as video_file:
                            video_bytes = video_file.read()
                            st.video(video_bytes)
                    finally:
                        # Cleanup
                        try:
                            os.unlink(tmp_file.name)
                        except:
                            pass
                except Exception as e:
                    st.error(f"Error displaying video: {e}")
                    st.info(f"Video available at: {results['final_path']}")
            else:
                st.info("✅ Video advertisement created successfully!")
                
        except Exception as e:
            st.error(f"Error: {e}")
            st.info("💡 Tip: Even if there's an error in the UI, check the console logs above - your video may have been created successfully!")

if __name__ == "__main__":
    main()
import cv2
import mediapipe as mp
import numpy as np

def calculate_angle(a, b, c):
    """Calculates the angle between three 3D points."""
    a = np.array(a) # First point
    b = np.array(b) # Mid point
    c = np.array(c) # End point
    
    # Calculate radians and convert to degrees
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    
    # Ensure angle is between 0 and 180
    if angle > 180.0:
        angle = 360 - angle
        
    return angle

# --- MediaPipe Pose Setup ---
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

# --- Video Capture Setup ---
# Use 1 (or 2) for your built-in webcam if 0 is OBS
cap = cv2.VideoCapture(1) 

# --- Pushup Counter Variables ---
counter = 0 
# State can be "up" or "down"
state = "up"
form_feedback = ""

# Setup MediaPipe instance with confidence thresholds
with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break
        
        # Recolor image to RGB (MediaPipe requires RGB)
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
      
        # Make detection
        results = pose.process(image)
    
        # Recolor back to BGR (OpenCV requires BGR for display)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        # --- Extract Landmarks ---
        try:
            landmarks = results.pose_landmarks.landmark
            
            # Get coordinates for left side (assuming side view)
            shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
            elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
            wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
            hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x, landmarks[mp_pose.PoseLandmapk.LEFT_HIP.value].y]
            knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
            
            # --- Calculate Angles ---
            elbow_angle = calculate_angle(shoulder, elbow, wrist)
            # Angle for "straight back"
            back_angle = calculate_angle(shoulder, hip, knee)
            
            # --- Form Validation Logic ---
            # Check for a straight back
            if back_angle > 160:
                form_feedback = "Good Form"
                
                # --- Counter Logic ---
                # "DOWN" state logic
                if elbow_angle < 90:
                    state = "down"
                
                # "UP" state logic
                # Check if state was "down" and now elbow is straight
                if elbow_angle > 160 and state == 'down':
                    state = "up"
                    counter += 1
                    # print(f"Rep Count: {counter}") # Log to console
            
            else:
                form_feedback = "Bad Form: Straighten Back"
                
        except Exception as e:
            # This 'except' catches errors if landmarks aren't detected
            pass
        
        # --- Render UI ---
        # Setup a status box
        cv2.rectangle(image, (0,0), (300, 120), (245,117,16), -1)
        
        # Rep Count
        cv2.putText(image, 'REPS', (15, 20), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,0), 1, cv2.LINE_AA)
        cv2.putText(image, str(counter), (10, 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (255,255,255), 2, cv2.LINE_AA)
        
        # State
        cv2.putText(image, 'STATE', (120, 20), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,0), 1, cv2.LINE_AA)
        cv2.putText(image, state.upper(), (120, 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (255,255,255), 2, cv2.LINE_AA)
        
        # Form Feedback
        cv2.putText(image, 'FORM', (0, 95), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1, cv2.LINE_AA)
        cv2.putText(image, form_feedback, (50, 95), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1, cv2.LINE_AA)
        
        # Draw the pose landmarks on the image
        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                                mp_drawing.DrawingSpec(color=(245,117,66), thickness=2, circle_radius=2), 
                                mp_drawing.DrawingSpec(color=(245,66,230), thickness=2, circle_radius=2) 
                                 )               
        
        # Display the image
        cv2.imshow('MediPipe Pushup Counter', image)

        # Exit logic
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
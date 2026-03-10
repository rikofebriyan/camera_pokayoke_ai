# feature_extractor.py

import numpy as np


def extract_features(hand_landmarks, pose_landmarks=None):

    feature = []

    # =========================
    # HAND LANDMARKS (21)
    # =========================
    hand_pts = np.array([[lm.x, lm.y] for lm in hand_landmarks])

    wrist = hand_pts[0]

    hand_pts = hand_pts - wrist

    scale = np.max(np.linalg.norm(hand_pts, axis=1))

    if scale > 0:
        hand_pts = hand_pts / scale

    feature.extend(hand_pts.flatten())

    # =========================
    # POSE LANDMARKS (33)
    # =========================
    if pose_landmarks is not None:

        pose_pts = np.array([[lm.x, lm.y] for lm in pose_landmarks.landmark])

        # gunakan bahu kiri sebagai referensi
        ref = pose_pts[11]

        pose_pts = pose_pts - ref

        scale = np.max(np.linalg.norm(pose_pts, axis=1))

        if scale > 0:
            pose_pts = pose_pts / scale

        feature.extend(pose_pts.flatten())

    else:

        # jika pose tidak terdeteksi
        feature.extend([0] * 66)

    return np.array(feature)

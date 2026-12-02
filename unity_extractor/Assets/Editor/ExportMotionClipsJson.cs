using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;

public static class ExportMotionClipsJson
{
    private struct RestTransform
    {
        public Transform tr;
        public Vector3 localPos;
        public Quaternion localRot;
        public Vector3 localScale;
        public Vector3 worldPos;
        public Quaternion worldRot;
    }

    private static string F(float v) => v.ToString("R", CultureInfo.InvariantCulture);

    private static string Vec3Json(Vector3 v) =>
        $"[{F(v.x)},{F(v.y)},{F(v.z)}]";

    private static string QuatJson(Quaternion q) =>
        $"[{F(q.x)},{F(q.y)},{F(q.z)},{F(q.w)}]";

    private static string Esc(string s) =>
        s.Replace("\\", "\\\\").Replace("\"", "\\\"");

    public static void Run()
    {
        string jobPath = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "..", "scratch", "unity_export_job.txt"));
        if (!File.Exists(jobPath))
        {
            Debug.LogError("Job file not found: " + jobPath);
            return;
        }

        string[] lines = File.ReadAllLines(jobPath);
        if (lines.Length < 4)
        {
            Debug.LogError("Job file needs at least 4 lines (charBundle, motionBundle, outJson, clip1...)");
            return;
        }

        string charBundlePath = lines[0].Trim();
        string motionBundlePath = lines[1].Trim();
        string outJsonPath = lines[2].Trim();

        List<string> requestedClips = new List<string>();
        for (int i = 3; i < lines.Length; i++)
        {
            string c = lines[i].Trim();
            if (!string.IsNullOrEmpty(c)) requestedClips.Add(c);
        }

        AssetBundle motionBundle = AssetBundle.LoadFromFile(motionBundlePath);
        if (motionBundle == null)
        {
            Debug.LogError("Failed to load motionBundle: " + motionBundlePath);
            return;
        }

        Dictionary<string, AnimationClip> clipMap = new Dictionary<string, AnimationClip>(StringComparer.OrdinalIgnoreCase);
        foreach (AnimationClip clip in motionBundle.LoadAllAssets<AnimationClip>())
        {
            if (clip != null && !clipMap.ContainsKey(clip.name))
            {
                clipMap[clip.name] = clip;
            }
        }
        Debug.Log($"Loaded {clipMap.Count} AnimationClips from motion bundle.");

        AssetBundle charBundle = AssetBundle.LoadFromFile(charBundlePath);
        if (charBundle == null)
        {
            Debug.LogError("Failed to load charBundle: " + charBundlePath);
            motionBundle.Unload(true);
            return;
        }

        GameObject prefab = null;
        foreach (GameObject go in charBundle.LoadAllAssets<GameObject>())
        {
            if (go != null && go.GetComponentInChildren<Animator>() != null)
            {
                prefab = go;
                break;
            }
        }
        if (prefab == null)
        {
            var allGos = charBundle.LoadAllAssets<GameObject>();
            if (allGos.Length > 0) prefab = allGos[0];
        }

        if (prefab == null)
        {
            Debug.LogError("No character prefab found in: " + charBundlePath);
            charBundle.Unload(true);
            motionBundle.Unload(true);
            return;
        }

        GameObject instance = UnityEngine.Object.Instantiate(prefab, Vector3.zero, Quaternion.identity);
        Transform[] transforms = instance.GetComponentsInChildren<Transform>(true);

        List<RestTransform> restList = new List<RestTransform>(transforms.Length);
        foreach (Transform tr in transforms)
        {
            restList.Add(new RestTransform
            {
                tr = tr,
                localPos = tr.localPosition,
                localRot = tr.localRotation,
                localScale = tr.localScale,
                worldPos = tr.position,
                worldRot = tr.rotation
            });
        }

        StringBuilder sb = new StringBuilder(1024 * 256);
        sb.Append("{\n");
        sb.Append($"  \"prefab_name\": \"{Esc(prefab.name)}\",\n");

        // Write rest pose
        sb.Append("  \"rest_pose\": [\n");
        for (int i = 0; i < restList.Count; i++)
        {
            RestTransform rt = restList[i];
            string pName = rt.tr.parent != null ? rt.tr.parent.name : "None";
            sb.Append($"    {{\"bone_name\": \"{Esc(rt.tr.name)}\", \"parent_name\": \"{Esc(pName)}\", \"world_pos\": {Vec3Json(rt.worldPos)}, \"world_rot\": {QuatJson(rt.worldRot)}, \"local_pos\": {Vec3Json(rt.localPos)}, \"local_rot\": {QuatJson(rt.localRot)}}}");
            sb.Append(i < restList.Count - 1 ? ",\n" : "\n");
        }
        sb.Append("  ],\n");

        // Sample clips
        sb.Append("  \"clips\": {\n");
        int writtenClips = 0;
        const float fps = 30f;

        foreach (string reqName in requestedClips)
        {
            if (!clipMap.TryGetValue(reqName, out AnimationClip clip))
            {
                Debug.LogWarning("Clip not found in motion bundle: " + reqName);
                continue;
            }

            // Reset to exact rest pose before sampling
            foreach (RestTransform rt in restList)
            {
                rt.tr.localPosition = rt.localPos;
                rt.tr.localRotation = rt.localRot;
                rt.tr.localScale = rt.localScale;
            }

            float duration = clip.length;
            int numSteps = Mathf.Max(1, Mathf.RoundToInt(duration * fps));
            int totalFrames = numSteps + 1;

            if (writtenClips > 0) sb.Append(",\n");
            writtenClips++;

            sb.Append($"    \"{Esc(clip.name)}\": {{\n");
            sb.Append($"      \"duration\": {F(duration)},\n");
            sb.Append($"      \"fps\": {F(fps)},\n");
            sb.Append($"      \"frames\": [\n");

            for (int f = 0; f < totalFrames; f++)
            {
                float t = (f == totalFrames - 1) ? duration : (f * duration / numSteps);
                clip.SampleAnimation(instance, t);

                sb.Append($"        {{\"time\": {F(t)}, \"bones\": {{");
                for (int b = 0; b < restList.Count; b++)
                {
                    Transform tr = restList[b].tr;
                    sb.Append($"\"{Esc(tr.name)}\": {{\"wp\": {Vec3Json(tr.position)}, \"wr\": {QuatJson(tr.rotation)}}}");
                    if (b < restList.Count - 1) sb.Append(",");
                }
                sb.Append("}}");
                sb.Append(f < totalFrames - 1 ? ",\n" : "\n");
            }
            sb.Append("      ]\n");
            sb.Append("    }");
            Debug.Log($"Sampled clip {clip.name}: {duration}s ({totalFrames} frames)");
        }

        sb.Append("\n  }\n");
        sb.Append("}\n");

        Directory.CreateDirectory(Path.GetDirectoryName(outJsonPath));
        File.WriteAllText(outJsonPath, sb.ToString(), Encoding.UTF8);
        Debug.Log("Saved sampled clips JSON to: " + outJsonPath);

        UnityEngine.Object.DestroyImmediate(instance);
        charBundle.Unload(true);
        motionBundle.Unload(true);
    }
}

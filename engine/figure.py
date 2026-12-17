"""人像美化（美颜 / 美体 / 美妆 / 肤色）。FigureEffect 与元数据来自 capcut-mate
（github.com/Hommy-master/capcut-mate，Apache License 2.0），按 OneDraft 需要做了最小改动：
写进草稿时走"保存后补丁"，不改动本机安装的 pyJianYingDraft。"""
import uuid, json
from typing import Any, Dict, List
from beauty_meta import BeautyMeta, MAKEUP_ROOT, BEAUTY_CATALOG, SKIN_TONE_PRESETS, build_figure_algorithm_path

class FigureEffect:
    """人像美化素材，导出到 materials.effects，type 为 figure 或 makeup_root。"""

    global_id: str
    meta: BeautyMeta
    """美颜元数据"""
    intensity: float
    """强度，0~1。makeup-root 固定为 0。"""
    cold_warm: float
    """肤色冷暖，0~1（仅肤色使用，其它素材为 0）。"""
    algorithm_artifact_path: str

    def __init__(self, meta: BeautyMeta, intensity: float, *,
                 cold_warm: float = 0.0, algorithm_artifact_path: str = ""):
        """intensity 为剪映滑杆原值 0~100；cold_warm 为肤色冷暖原值 0~99，其它素材忽略。

        内部按 ÷100 / ÷meta.cold_warm_divisor 归一后写入草稿。
        不需要算法路径的素材（美白、全部美体、肤色）忽略 algorithm_artifact_path。
        """
        if not meta.supported or not meta.resource_id:
            raise ValueError(f"beauty effect unavailable: {meta.name}")
        if not 0.0 <= intensity <= 100.0:
            raise ValueError(f"beauty intensity out of range: {intensity}")
        if meta.cold_warm_key and not 0.0 <= cold_warm <= meta.cold_warm_divisor:
            raise ValueError(f"skin tone temperature out of range: {cold_warm}")
        self.global_id = uuid.uuid4().hex
        self.meta = meta
        self.intensity = intensity / 100.0
        self.cold_warm = cold_warm / meta.cold_warm_divisor if meta.cold_warm_key else 0.0
        self.algorithm_artifact_path = algorithm_artifact_path if meta.needs_algorithm_path else ""

    def set_intensity(self, intensity: float) -> None:
        """更新强度（剪映滑杆原值 0~100），不更换素材 id。"""
        if not 0.0 <= intensity <= 100.0:
            raise ValueError(f"beauty intensity out of range: {intensity}")
        self.intensity = intensity / 100.0

    def set_cold_warm(self, cold_warm: float) -> None:
        """更新肤色冷暖（剪映滑杆原值 0~99）；非肤色素材忽略。"""
        if not self.meta.cold_warm_key:
            return
        if not 0.0 <= cold_warm <= self.meta.cold_warm_divisor:
            raise ValueError(f"skin tone temperature out of range: {cold_warm}")
        self.cold_warm = cold_warm / self.meta.cold_warm_divisor

    def export_json(self) -> Dict[str, Any]:
        face_adjust_params: List[Dict[str, Any]] = []
        if self.meta.intensity_mode == "adjust_param":
            adjust_params = [{
                "default_value": 0.0,
                "name": self.meta.adjust_param_name,
                "value": self.intensity,
            }]
            value = 0.0
        elif self.meta.intensity_mode == "face_adjust":
            adjust_params = []
            value = 0.0
            face_params: List[Dict[str, Any]] = []
            if self.meta.cold_warm_key:
                face_params.append({
                    "default_value": 0.0,
                    "name": self.meta.cold_warm_key,
                    "value": self.cold_warm,
                })
            if self.meta.face_adjust_param_name:
                face_params.append({
                    "default_value": 0.0,
                    "name": self.meta.face_adjust_param_name,
                    "value": self.intensity,
                })
            face_adjust_params = [{
                "adjust_params": face_params,
                "disable_part": [],
                "enable": True,
                "face_id": self.meta.face_id,
            }]
        else:
            adjust_params = []
            value = self.intensity

        return {
            "adjust_params": adjust_params,
            "algorithm_artifact_path": self.algorithm_artifact_path,
            "apply_target_type": 0,
            "bloom_params": None,
            "category_id": self.meta.category_id,
            "category_name": "",
            "color_match_info": {
                "source_feature_path": "",
                "target_feature_path": "",
                "target_image_path": "",
            },
            "effect_id": "",
            "enable_skin_tone_correction": False,
            "exclusion_group": list(self.meta.exclusion_group),
            "face_adjust_params": face_adjust_params,
            "formula_id": "",
            "id": self.global_id,
            "intensity_key": self.meta.intensity_key,
            "multi_language_current": "",
            "name": self.meta.draft_name,
            "panel_id": "",
            "platform": "all",
            "request_id": "",
            "resource_id": self.meta.resource_id,
            "source_platform": 0,
            "sub_type": self.meta.sub_type,
            "time_range": None,
            "type": self.meta.material_type,
            "value": value,
            "version": "",
            # 不导出 path：剪映按 resource_id 下载，本地缓存路径不可移植
        }



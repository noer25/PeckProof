# -*- coding: utf-8 -*-
"""
啄文（PeckProof） 词典加载模块
加载和管理离线词库文件
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class DictionaryLoader:
    """词典加载器"""
    
    def __init__(self, dict_dir: Path = None):
        self.dict_dir = dict_dir or Path(__file__).parent.parent.parent / "dict"
        self.wrong_chars = []
        self.confused_words = []
        self.grammar_rules = []
        
    def load_all_dictionaries(self):
        """加载所有词典"""
        self.load_wrong_chars()
        self.load_confused_words()
        self.load_grammar_rules()
        
    def load_wrong_chars(self):
        """加载错字词典"""
        file_path = self.dict_dir / "wrong_chars.json"
        self.wrong_chars = self._load_json_file(file_path, [])
        logger.info(f"加载错字词典: {len(self.wrong_chars)} 条")
        
    def load_confused_words(self):
        """加载易混淆词词典"""
        file_path = self.dict_dir / "confused_words.json"
        self.confused_words = self._load_json_file(file_path, [])
        logger.info(f"加载易混淆词词典: {len(self.confused_words)} 条")
        
    def load_grammar_rules(self):
        """加载病句规则词典"""
        file_path = self.dict_dir / "grammar_rules.json"
        self.grammar_rules = self._load_json_file(file_path, [])
        logger.info(f"加载病句规则词典: {len(self.grammar_rules)} 条")
        
    def _load_json_file(self, file_path: Path, default: Any) -> Any:
        """加载JSON文件"""
        try:
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return data
            else:
                logger.warning(f"词典文件不存在: {file_path}")
                return default
        except json.JSONDecodeError as e:
            logger.error(f"词典文件格式错误: {file_path}, 错误: {e}")
            return default
        except Exception as e:
            logger.error(f"加载词典文件失败: {file_path}, 错误: {e}")
            return default
            
    def get_wrong_chars(self) -> List[Dict[str, str]]:
        """获取错字词典"""
        return self.wrong_chars
        
    def get_confused_words(self) -> List[Dict[str, str]]:
        """获取易混淆词词典"""
        return self.confused_words
        
    def get_grammar_rules(self) -> List[Dict[str, str]]:
        """获取病句规则词典"""
        return self.grammar_rules
        
    def create_default_dictionaries(self):
        """创建默认词典文件"""
        self.dict_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建错字词典
        wrong_chars = [
            {"error": "按装", "correct": "安装"},
            {"error": "甘败下风", "correct": "甘拜下风"},
            {"error": "自抱自弃", "correct": "自暴自弃"},
            {"error": "针贬", "correct": "针砭"},
            {"error": "泊来品", "correct": "舶来品"},
            {"error": "脉博", "correct": "脉搏"},
            {"error": "松驰", "correct": "松弛"},
            {"error": "一愁莫展", "correct": "一筹莫展"},
            {"error": "穿流不息", "correct": "川流不息"},
            {"error": "精萃", "correct": "精粹"},
            {"error": "重迭", "correct": "重叠"},
            {"error": "渡假村", "correct": "度假村"},
            {"error": "防碍", "correct": "妨碍"},
            {"error": "幅射", "correct": "辐射"},
            {"error": "气慨", "correct": "气概"},
            {"error": "粗旷", "correct": "粗犷"},
            {"error": "震憾", "correct": "震撼"},
            {"error": "凑和", "correct": "凑合"},
            {"error": "侯车室", "correct": "候车室"},
            {"error": "迫不急待", "correct": "迫不及待"},
            {"error": "既使", "correct": "即使"},
            {"error": "一如继往", "correct": "一如既往"},
            {"error": "草管人命", "correct": "草菅人命"},
            {"error": "娇揉造作", "correct": "矫揉造作"},
            {"error": "挖墙角", "correct": "挖墙脚"},
            {"error": "一诺千斤", "correct": "一诺千金"},
            {"error": "不径而走", "correct": "不胫而走"},
            {"error": "峻工", "correct": "竣工"},
            {"error": "不落巢臼", "correct": "不落窠臼"},
            {"error": "烩炙人口", "correct": "脍炙人口"},
            {"error": "打腊", "correct": "打蜡"},
            {"error": "死皮癞脸", "correct": "死皮赖脸"},
            {"error": "兰天白云", "correct": "蓝天白云"},
            {"error": "鼎立相助", "correct": "鼎力相助"},
            {"error": "再接再励", "correct": "再接再厉"},
            {"error": "老俩口", "correct": "老两口"},
            {"error": "黄梁美梦", "correct": "黄粱美梦"},
            {"error": "了望", "correct": "瞭望"},
            {"error": "水笼头", "correct": "水龙头"},
            {"error": "杀戳", "correct": "杀戮"},
            {"error": "痉孪", "correct": "痉挛"},
            {"error": "美仑美奂", "correct": "美轮美奂"},
            {"error": "罗嗦", "correct": "啰嗦"},
            {"error": "蛛丝蚂迹", "correct": "蛛丝马迹"},
            {"error": "萎糜不振", "correct": "萎靡不振"},
            {"error": "沉缅", "correct": "沉湎"},
            {"error": "名信片", "correct": "明信片"},
            {"error": "默守成规", "correct": "墨守成规"},
            {"error": "大姆指", "correct": "大拇指"},
            {"error": "沤心沥血", "correct": "呕心沥血"},
            {"error": "凭添", "correct": "平添"},
            {"error": "出奇不意", "correct": "出其不意"},
            {"error": "修茸", "correct": "修葺"},
            {"error": "亲睐", "correct": "青睐"},
            {"error": "磬竹难书", "correct": "罄竹难书"},
            {"error": "入场卷", "correct": "入场券"},
            {"error": "声名雀起", "correct": "声名鹊起"},
            {"error": "发韧", "correct": "发轫"},
            {"error": "搔痒病", "correct": "瘙痒病"},
            {"error": "欣尝", "correct": "欣赏"},
            {"error": "谈笑风声", "correct": "谈笑风生"},
            {"error": "人情事故", "correct": "人情世故"},
            {"error": "有持无恐", "correct": "有恃无恐"},
            {"error": "额首称庆", "correct": "额手称庆"},
            {"error": "追朔", "correct": "追溯"},
            {"error": "鬼鬼崇崇", "correct": "鬼鬼祟祟"},
            {"error": "金榜提名", "correct": "金榜题名"},
            {"error": "走头无路", "correct": "走投无路"},
            {"error": "趋之若骛", "correct": "趋之若鹜"},
            {"error": "迁徒", "correct": "迁徙"},
            {"error": "洁白无暇", "correct": "洁白无瑕"},
            {"error": "九宵", "correct": "九霄"},
            {"error": "宣泄", "correct": "宣泄"},
            {"error": "寒喧", "correct": "寒暄"},
            {"error": "弦律", "correct": "旋律"},
            {"error": "膺品", "correct": "赝品"},
            {"error": "不能自己", "correct": "不能自已"},
            {"error": "尤如", "correct": "犹如"},
            {"error": "竭泽而鱼", "correct": "竭泽而渔"},
            {"error": "滥芋充数", "correct": "滥竽充数"},
            {"error": "世外桃园", "correct": "世外桃源"},
            {"error": "脏款", "correct": "赃款"},
            {"error": "醮水", "correct": "蘸水"},
            {"error": "蜇伏", "correct": "蛰伏"},
            {"error": "装祯", "correct": "装帧"},
            {"error": "饮鸠止渴", "correct": "饮鸩止渴"},
            {"error": "坐阵", "correct": "坐镇"},
            {"error": "旁证博引", "correct": "旁征博引"},
            {"error": "灸手可热", "correct": "炙手可热"},
            {"error": "九洲", "correct": "九州"},
            {"error": "床第之私", "correct": "床笫之私"},
            {"error": "姿意妄为", "correct": "恣意妄为"},
            {"error": "编篡", "correct": "编纂"},
            {"error": "做月子", "correct": "坐月子"},
            {"error": "朗颂", "correct": "朗诵"},
            {"error": "开消", "correct": "开销"},
            {"error": "刻划", "correct": "刻画"},
            {"error": "其它", "correct": "其他"},
            {"error": "帐蓬", "correct": "帐篷"},
            {"error": "克苦", "correct": "刻苦"},
            {"error": "惨忍", "correct": "残忍"},
            {"error": "报歉", "correct": "抱歉"},
            {"error": "颠簸", "correct": "颠簸"},
            {"error": "报怨", "correct": "抱怨"},
            {"error": "辩别", "correct": "辨别"},
            {"error": "拔涉", "correct": "跋涉"},
            {"error": "班点", "correct": "斑点"},
            {"error": "包伏", "correct": "包袱"},
            {"error": "报效", "correct": "报效"},
            {"error": "抱负", "correct": "抱负"},
            {"error": "暴燥", "correct": "暴躁"},
            {"error": "卑恭屈膝", "correct": "卑躬屈膝"},
            {"error": "倍感", "correct": "倍感"},
            {"error": "笨绌", "correct": "笨拙"},
            {"error": "笔划", "correct": "笔画"},
            {"error": "庇漏", "correct": "纰漏"},
            {"error": "敝端", "correct": "弊端"},
            {"edit": "编辑", "correct": "编辑"},
            {"error": "鞭鞑", "correct": "鞭挞"},
            {"error": "变本加利", "correct": "变本加厉"},
            {"error": "辨论", "correct": "辩论"},
            {"error": "憋扭", "correct": "别扭"},
            {"error": "秉公", "correct": "秉公"},
            {"error": "病入膏盲", "correct": "病入膏肓"},
            {"error": "拨乱返正", "correct": "拨乱反正"},
            {"error": "博得", "correct": "博得"},
            {"error": "搏取", "correct": "博取"},
            {"error": "不防", "correct": "不妨"},
            {"error": "不记其数", "correct": "不计其数"},
            {"error": "不加思索", "correct": "不假思索"},
            {"error": "不径之谈", "correct": "不经之谈"},
            {"error": "不醒人事", "correct": "不省人事"},
            {"error": "不厌其繁", "correct": "不厌其烦"},
            {"error": "步署", "correct": "部署"},
            {"error": "布署", "correct": "部署"},
            {"error": "部置", "correct": "布置"}
        ]
        
        # 创建易混淆词词典
        confused_words = [
            {"error": "的", "correct": "地", "context": "动词前"},
            {"error": "地", "correct": "的", "context": "名词前"},
            {"error": "得", "correct": "的", "context": "名词前"},
            {"error": "做", "correct": "作", "context": "抽象动作"},
            {"error": "作", "correct": "做", "context": "具体动作"},
            {"error": "在", "correct": "再", "context": "表示重复"},
            {"error": "再", "correct": "在", "context": "表示位置"},
            {"error": "像", "correct": "象", "context": "表示形状"},
            {"error": "象", "correct": "像", "context": "表示相似"},
            {"error": "带", "correct": "戴", "context": "佩戴饰品"},
            {"error": "戴", "correct": "带", "context": "携带物品"},
            {"error": "以", "correct": "已", "context": "表示完成"},
            {"error": "已", "correct": "以", "context": "表示目的"},
            {"error": "及", "correct": "即", "context": "表示就是"},
            {"error": "即", "correct": "及", "context": "表示和"},
            {"error": "决", "correct": "绝", "context": "表示绝对"},
            {"error": "绝", "correct": "决", "context": "表示决定"},
            {"error": "需", "correct": "须", "context": "表示必须"},
            {"error": "须", "correct": "需", "context": "表示需要"},
            {"error": "反映", "correct": "反应", "context": "化学反应"},
            {"error": "反应", "correct": "反映", "context": "反映情况"},
            {"error": "权利", "correct": "权力", "context": "国家权力"},
            {"error": "权力", "correct": "权利", "context": "公民权利"},
            {"error": "义气", "correct": "意气", "context": "意气风发"},
            {"error": "意气", "correct": "义气", "context": "讲义气"},
            {"error": "盈利", "correct": "营利", "context": "以营利为目的"},
            {"error": "营利", "correct": "盈利", "context": "盈利多少"},
            {"error": "启用", "correct": "起用", "context": "起用人才"},
            {"error": "起用", "correct": "启用", "context": "启用新方案"},
            {"error": "学历", "correct": "学力", "context": "同等学力"},
            {"error": "学力", "correct": "学历", "context": "学历证书"}
        ]
        
        # 创建病句规则词典
        grammar_rules = [
            {
                "pattern": "SPECIAL_DEDUPE_CHECK",
                "description": "连续重复词"
            },
            {
                "pattern": "通过.{2,}使",
                "description": "滥用介词导致主语残缺"
            },
            {
                "pattern": "对于.{2,}来说",
                "description": "句式杂糅"
            },
            {
                "pattern": "大约.{2,}左右",
                "description": "成分赘余"
            },
            {
                "pattern": "约.{2,}左右",
                "description": "成分赘余"
            },
            {
                "pattern": "近.{2,}左右",
                "description": "成分赘余"
            },
            {
                "pattern": "超过.{2,}以上",
                "description": "成分赘余"
            },
            {
                "pattern": "不足.{2,}以下",
                "description": "成分赘余"
            },
            {
                "pattern": "防止.{2,}不再",
                "description": "否定不当"
            },
            {
                "pattern": "避免.{2,}不再",
                "description": "否定不当"
            },
            {
                "pattern": "难道.{2,}否认",
                "description": "否定不当"
            },
            {
                "pattern": "难道.{2,}不是",
                "description": "否定不当"
            }
        ]
        
        # 保存词典文件
        self._save_json_file(self.dict_dir / "wrong_chars.json", wrong_chars)
        self._save_json_file(self.dict_dir / "confused_words.json", confused_words)
        self._save_json_file(self.dict_dir / "grammar_rules.json", grammar_rules)
        
        logger.info("默认词典文件已创建")
        
    def _save_json_file(self, file_path: Path, data: Any):
        """保存JSON文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存词典文件失败: {file_path}, 错误: {e}")
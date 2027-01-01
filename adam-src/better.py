# лица аула: никого из предков не изображают, просто разные люди разного возраста. имя -> (формы, кожа, рост головы, брови)
from mh import *
def mix(g,young,old,**k):
    d={f'asian-{g}-young':young,f'asian-{g}-old':old,f'universal-{g}-young-averagemuscle-averageweight':young,f'universal-{g}-old-averagemuscle-averageweight':old};d.update({n.replace('__','/').replace('_','-'):v for n,v in k.items()})
    # общее для казахского лица (по описаниям антропологов: лицо широкое и высокое, скулы выступают, глазная щель уже, складка века, переносье невысокое)
    for n,v in KZ.items():d[n]=min(.85,d.get(n,0)+v*(1. if g=='male' else .7))
    return d
KZ={'cheek/cheek-bones-incr':.20,'cheek/cheek-volume-incr':.22,'head/head-scale-horiz-incr':.16,'head/head-round':.18,'chin/chin-width-incr':.22,'chin/chin-bones-incr':.18,'eyes/eye-height2-decr':.26,'eyes/eye-epicanthus-in':.30,'eyes/eye-eyefold-down':.30,'eyes/eye-corner2-up':.10,'nose/nose-scale-depth-decr':.16,'nose/nose-width2-incr':.18,'nose/nose-scale-horiz-incr':.24,'nose/nose-scale-vert-decr':.14,'nose/nose-point-width-incr':.20,'mouth/mouth-upperlip-volume-incr':.20,'mouth/mouth-lowerlip-volume-incr':.24,'mouth/mouth-scale-horiz-incr':.14,'forehead/forehead-scale-vert-decr':.20} # поправлено 01.01.2027 по живым образцам: лицо широкое и округлое, низ лица полный, нос короткий и широкий, губы полные, лоб невысокий
def baby(g,k,**q):
    d={f'asian-{g}-child':k,f'universal-{g}-child-averagemuscle-averageweight':k,f'asian-{g}-baby':1-k,f'universal-{g}-baby-averagemuscle-averageweight':1-k};d.update({n.replace('__','/').replace('_','-'):v for n,v in q.items()});return d
BET=dict(
 jigit=(mix('male',.95,.05,cheek__cheek_bones_incr=.35,nose__nose_scale_vert_incr=.15,chin__chin_width_incr=.25,eyes__eye_scale_incr=.15,head__head_oval=.2),'young_asian_male',12),
 er=(mix('male',.62,.38,cheek__cheek_bones_incr=.5,nose__nose_hump_incr=.35,nose__nose_scale_depth_incr=.25,chin__chin_width_incr=.4,head__head_rectangular=.3,eyebrows__eyebrows_trans_down=.1,mouth__mouth_angles_up=.15),'middleage_asian_male',9),
 keng=(mix('male',.70,.30,head__head_round=.30,head__head_fat_incr=.18,cheek__cheek_volume_incr=.15,nose__nose_scale_horiz_incr=.40,nose__nose_scale_vert_decr=.20,chin__chin_width_incr=.30,eyes__eye_scale_decr=.20,mouth__mouth_scale_horiz_incr=.25,eyebrows__eyebrows_angle_up=.2),'middleage_asian_male',9),
 uzyn=(mix('male',.50,.50,head__head_oval=.35,head__head_scale_horiz_decr=.12,cheek__cheek_volume_decr=.35,cheek__cheek_bones_incr=.60,nose__nose_scale_vert_incr=.45,nose__nose_hump_incr=.60,nose__nose_scale_depth_incr=.35,chin__chin_height_incr=.25,chin__chin_triangle=.15,eyes__eye_bag_incr=.2),'middleage_asian_male',12),
 myqty=(mix('male',.55,.45,head__head_square=.40,chin__chin_width_incr=.45,chin__chin_prominent_incr=.35,chin__chin_bones_incr=.45,cheek__cheek_bones_incr=.30,nose__nose_width2_incr=.35,nose__nose_flaring_incr=.3,eyebrows__eyebrows_trans_down=.30,forehead__forehead_scale_vert_decr=.30,neck__neck_scale_horiz_incr=.3),'middleage_asian_male',9),
 jas=(mix('male',.90,.10,head__head_diamond=.18,nose__nose_point_up=.45,nose__nose_scale_depth_decr=.25,cheek__cheek_bones_incr=.65,chin__chin_triangle=.15,eyes__eye_scale_incr=.12,mouth__mouth_upperlip_volume_incr=.3,ears__ear_wing_incr=.35),'young_asian_male',12),
 batyr=(mix('male',.45,.55,cheek__cheek_bones_incr=.6,head__head_square=.45,chin__chin_width_incr=.5,chin__chin_prominent_incr=.3,nose__nose_hump_incr=.5,nose__nose_scale_vert_incr=.25,eyebrows__eyebrows_trans_down=.35,neck__neck_scale_horiz_incr=.4),'middleage_asian_male',9),
 ata=(mix('male',.0,1.,head__head_fat_decr=.35,head__head_age_incr=.45,cheek__cheek_volume_decr=.45,cheek__cheek_bones_incr=.45,nose__nose_scale_depth_incr=.35,nose__nose_hump_incr=.3,ears__ear_scale_incr=.35,eyes__eye_bag_incr=.35,head__head_oval=.3,mouth__mouth_angles_up=.3),'old_asian_male',9),
 ata2=(mix('male',.08,.92,head__head_round=.45,head__head_fat_incr=.30,head__head_age_incr=.25,nose__nose_scale_horiz_incr=.35,ears__ear_scale_incr=.3,eyes__eye_bag_incr=.3,mouth__mouth_angles_up=.4),'old_asian_male',9),
 ana=(mix('female',.75,.25,cheek__cheek_bones_incr=.30,mouth__mouth_angles_up=.25,head__head_oval=.25,eyes__eye_scale_incr=.10),'middleage_asian_female',1),
 kelin=(mix('female',1.,.0,cheek__cheek_bones_incr=.25,mouth__mouth_angles_up=.35,head__head_oval=.35,eyes__eye_scale_incr=.18,nose__nose_scale_horiz_decr=.15),'young_asian_female',1),
 aje=(mix('female',.05,.95,head__head_age_incr=.40,cheek__cheek_bones_incr=.35,cheek__cheek_volume_decr=.2,mouth__mouth_angles_up=.35,eyes__eye_bag_incr=.25,head__head_round=.2),'old_asian_female',1),
 ul=(baby('male',.72,mouth__mouth_angles_up=.3,cheek__cheek_volume_incr=.2,eyes__eye_scale_incr=.1),'young_asian_male',1),
 qyz=(baby('female',.70,mouth__mouth_angles_up=.4,cheek__cheek_volume_incr=.15,eyes__eye_scale_incr=.15),'young_asian_female',1))

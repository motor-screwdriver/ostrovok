import 'package:flutter/material.dart';
import 'package:odin_app/core/labels.dart';

/// Иконки признаков, групп, методов и сторон света: одна иконка вместо подписи там, где смысл очевиден.
const _features = <String, IconData>{
  'sea_view': Icons.water_rounded,
  'sunset_view': Icons.wb_twilight_rounded,
  'sunrise_over_sea': Icons.wb_sunny_rounded,
  'montjuic_view': Icons.landscape_rounded,
  'tibidabo_view': Icons.landscape_rounded,
  'sagrada_familia_view': Icons.church_rounded,
  'daylight': Icons.light_mode_rounded,
  'street_canyon': Icons.location_city_rounded,
  'quiet_side': Icons.volume_off_rounded,
  'night_leisure_noise': Icons.nightlife_rounded,
  'construction_nearby': Icons.construction_rounded,
  'events_on_dates': Icons.event_rounded,
  'tourist_crowd': Icons.groups_rounded,
  'walk_to_beach': Icons.beach_access_rounded,
  'walk_to_center': Icons.directions_walk_rounded,
  'walk_to_metro': Icons.subway_rounded,
  'airport_transfer': Icons.flight_rounded,
  'bike_share_nearby': Icons.pedal_bike_rounded,
  'car_access': Icons.directions_car_rounded,
  'uphill_effort': Icons.terrain_rounded,
  'cafe_nearby': Icons.local_cafe_rounded,
  'air_quality': Icons.air_rounded,
  'beach_water_quality': Icons.pool_rounded,
  'warm_sea_months': Icons.thermostat_rounded,
  'green_shade': Icons.forest_rounded,
  'park_nearby': Icons.park_rounded,
  'kids_playground': Icons.toys_rounded,
  'pediatric_hospital': Icons.local_hospital_rounded,
  'night_pharmacy': Icons.local_pharmacy_rounded,
  'store_24h': Icons.store_rounded,
  'late_food': Icons.restaurant_rounded,
  'pedestrian_streets': Icons.directions_walk_rounded,
  'city_wifi_nearby': Icons.wifi_rounded,
  'wifi_speed': Icons.wifi_rounded,
  'mobile_coverage': Icons.signal_cellular_alt_rounded,
  'floors': Icons.stairs_rounded,
  'year_built': Icons.history_rounded,
  'building_history': Icons.account_balance_rounded,
  'stars_official': Icons.star_rounded,
  'breakfast': Icons.free_breakfast_rounded,
  'pool': Icons.pool_rounded,
  'rooftop': Icons.roofing_rounded,
  'pets_allowed': Icons.pets_rounded,
  'accessible_rooms': Icons.accessible_rounded,
  'blackout_curtains': Icons.curtains_closed_rounded,
  'crib_available': Icons.crib_rounded,
  'late_checkin': Icons.schedule_rounded,
  'soundproofing': Icons.hearing_disabled_rounded,
  'rooms_facing': Icons.meeting_room_rounded,
  'family_quiet': Icons.family_restroom_rounded,
  'night_owl': Icons.dark_mode_rounded,
  'remote_work_friendly': Icons.laptop_mac_rounded,
  'romantic_sunset_stay': Icons.favorite_rounded,
  'ev_charging_nearby': Icons.ev_station_rounded,
};

const _groups = <String, IconData>{
  'view_light': Icons.visibility_rounded,
  'noise': Icons.volume_down_rounded,
  'access': Icons.directions_walk_rounded,
  'night_family': Icons.family_restroom_rounded,
  'environment': Icons.eco_rounded,
  'connectivity': Icons.wifi_rounded,
  'building': Icons.apartment_rounded,
  'hotelier': Icons.person_rounded,
  'composite': Icons.auto_awesome_mosaic_rounded,
};

const _methods = <String, IconData>{
  'geo_compute': Icons.satellite_alt_rounded,
  'official_dataset': Icons.verified_rounded,
  'osm_tag': Icons.map_rounded,
  'text_extract': Icons.article_rounded,
  'hotelier': Icons.person_rounded,
  'composite': Icons.join_inner_rounded,
};

IconData featureIcon(String code, {String? group}) =>
    _features[code] ?? _groups[group] ?? Icons.label_rounded;

IconData groupIcon(String group) => _groups[snake(group)] ?? Icons.label_rounded;

IconData methodIcon(String method) => _methods[snake(method)] ?? Icons.info_rounded;

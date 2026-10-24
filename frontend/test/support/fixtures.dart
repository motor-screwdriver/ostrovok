import 'dart:convert';
import 'dart:io';

import 'package:built_collection/built_collection.dart';
import 'package:built_value/serializer.dart';
import 'package:odin_app/api/serializers.dart';

Object? fixtureJson(String name) => jsonDecode(File('test/fixtures/$name').readAsStringSync());

T fixtureOne<T>(String name) =>
    odinSerializers.deserialize(fixtureJson(name), specifiedType: FullType(T))! as T;

BuiltList<T> fixtureList<T>(String name) =>
    odinSerializers.deserialize(
          fixtureJson(name),
          specifiedType: FullType(BuiltList, [FullType(T)]),
        )!
        as BuiltList<T>;

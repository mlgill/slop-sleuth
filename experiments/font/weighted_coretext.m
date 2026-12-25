#import <Foundation/Foundation.h>
#import <CoreText/CoreText.h>

// Shape unmodified text one line at a time, as in the HarfBuzz test.
CTFontRef faceWithTag(CGFontRef cg, NSString *tag) {
 NSDictionary *attrs=tag?@{(__bridge NSString*)kCTFontFeatureSettingsAttribute:
   @[@{(__bridge NSString*)kCTFontOpenTypeFeatureTag:tag,(__bridge NSString*)kCTFontOpenTypeFeatureValue:@1}]}:@{};
 CTFontDescriptorRef desc=CTFontDescriptorCreateWithAttributes((__bridge CFDictionaryRef)attrs);
 CTFontRef font=CTFontCreateWithGraphicsFont(cg,CGFontGetUnitsPerEm(cg),NULL,desc);
 CFRelease(desc);
 return font;
}

double measureFace(NSString *text, CTFontRef font) {
 double width=0;
 for(NSString *s in [text componentsSeparatedByCharactersInSet:NSCharacterSet.newlineCharacterSet]) {
  NSAttributedString *at=[[NSAttributedString alloc]initWithString:s attributes:@{(__bridge NSString*)kCTFontAttributeName:(__bridge id)font}];
  CTLineRef line=CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)at);
  width+=CTLineGetTypographicBounds(line,NULL,NULL,NULL);
  CFRelease(line);
 }
 return width;
}
double measure(NSString *text, CGFontRef cg, NSString *tag) {
 CTFontRef font=faceWithTag(cg,tag);
 double width=measureFace(text,font);
 CFRelease(font);
 return width;
}
CGFontRef fontAt(NSString *path) {
 CGDataProviderRef data=CGDataProviderCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:path]);
 CGFontRef font=CGFontCreateWithDataProvider(data);
 CGDataProviderRelease(data);
 return font;
}

int main(int argc,char **argv) {
 @autoreleasepool {
  CGFontRef original=fontAt(@"experiments/font/SlopSleuthSelect.ttf");
  CGFontRef font=fontAt(@"experiments/font/SlopSleuthWeighted.ttf");
  if(argc==2) {
   NSDictionary *fixture=[NSJSONSerialization JSONObjectWithData:[NSData dataWithContentsOfFile:@(argv[1])] options:0 error:nil];
   NSDictionary *cases=fixture[@"cases"],*tags=fixture[@"tags"];
   CTFontRef offFace=faceWithTag(font,nil);
   NSMutableDictionary *faces=[NSMutableDictionary new];
   for(NSString *profile in tags) faces[profile]=CFBridgingRelease(faceWithTag(font,tags[profile]));
   NSMutableDictionary *rows=[NSMutableDictionary new], *timings=[NSMutableDictionary new];
   for (NSString *name in cases) {
    NSString *text=cases[name];
    double off=measureFace(text,offFace);
    NSMutableDictionary *raw=[NSMutableDictionary new];
    for(NSString *profile in tags)
     raw[profile]=@((measureFace(text,(__bridge CTFontRef)faces[profile])-off)/64.0);
    rows[name]=@{@"off":@(off),@"raw":raw};
    if([name containsString:@"_"]) {
     int repetitions=[fixture[@"repetitions"] intValue];
     NSTimeInterval start=NSProcessInfo.processInfo.systemUptime;
     volatile double delta=0;
     for(int i=0;i<repetitions;i++) {
      for(NSString *profile in tags)
       delta+=measureFace(text,(__bridge CTFontRef)faces[profile])-measureFace(text,offFace);
     }
     timings[name]=@((NSProcessInfo.processInfo.systemUptime-start)*1000/(repetitions*tags.count));
    }
   }
   NSDictionary *result=@{@"cases":rows,@"timingsMsPerProfile":timings};
   NSData *data=[NSJSONSerialization dataWithJSONObject:result options:NSJSONWritingPrettyPrinted|NSJSONWritingSortedKeys error:nil];
   puts([[NSString alloc]initWithData:data encoding:NSUTF8StringEncoding].UTF8String);
   CFRelease(offFace); CGFontRelease(original); CGFontRelease(font);
   return 0;
  }
  NSMutableDictionary *cases=[NSMutableDictionary new];
  for(NSString *name in @[@"library-workshop",@"collaboration"]) {
   for(NSString *phase in @[@"before",@"after"]) {
    NSString *path=[NSString stringWithFormat:@"examples/%@/%@.md",name,phase];
    cases[[NSString stringWithFormat:@"%@_%@",name,phase]]=[NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:nil];
   }
  }
  for(NSString *s in @[@"in order to",@"robust",@"end result",@"whether or not",@"as of my knowledge cutoff."])
   cases[s]=s;
  NSMutableDictionary *result=[NSMutableDictionary new];
  for(NSString *key in cases) {
   NSString *s=cases[key];
   double off=measure(s,font,nil);
   NSMutableDictionary *raw=[NSMutableDictionary new];
   NSArray *profiles=@[@"Baseline",@"Casual",@"Professional",@"Leadership"];
   NSArray *tags=@[@"ss04",@"ss05",@"ss06",@"ss07"];
   for(int i=0;i<4;i++) raw[profiles[i]]=@((measure(s,font,tags[i])-off)/64.0);
   NSMutableDictionary *marks=[NSMutableDictionary new];
   for(NSString *tag in @[@"ss01",@"ss02",@"ss03"]) marks[tag]=@(measure(s,font,tag)-off);
   result[key]=@{@"off":@(off),@"original":@(measure(s,original,nil)),@"mark_deltas":marks,@"raw":raw};
  }
  NSData *data=[NSJSONSerialization dataWithJSONObject:result options:NSJSONWritingPrettyPrinted|NSJSONWritingSortedKeys error:nil];
  puts([[NSString alloc]initWithData:data encoding:NSUTF8StringEncoding].UTF8String);
  CGFontRelease(original); CGFontRelease(font);
 }
}

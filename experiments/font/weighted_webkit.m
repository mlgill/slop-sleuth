#import <WebKit/WebKit.h>
@interface Trial : NSObject<WKNavigationDelegate>
@end
@implementation Trial
- (void)webView:(WKWebView *)web didFinishNavigation:(WKNavigation *)nav {
 [web callAsyncJavaScript:@"await document.fonts.ready; return JSON.stringify(await run())" arguments:@{} inFrame:nil inContentWorld:WKContentWorld.pageWorld completionHandler:^(id result, NSError *e) {
  if(e){NSLog(@"%@",e);exit(1);}
  puts([result UTF8String]);exit(0);
 }];
}
- (void)webView:(WKWebView *)view didFailNavigation:(WKNavigation *)nav withError:(NSError *)e { NSLog(@"%@",e);exit(1); }
@end
int main(int argc,char **argv) {
 @autoreleasepool {
  [NSApplication sharedApplication];
  [NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
  WKWebViewConfiguration *config=[WKWebViewConfiguration new];
  config.websiteDataStore=WKWebsiteDataStore.nonPersistentDataStore;
  WKWebView *web=[[WKWebView alloc] initWithFrame:NSMakeRect(0,0,1280,800) configuration:config];
  Trial * __attribute__((objc_precise_lifetime)) delegate=[Trial new];
  web.navigationDelegate=delegate;
  NSString *argument=@(argv[1]);
  if([argument hasPrefix:@"http://127.0.0.1:"]) {
   [web loadRequest:[NSURLRequest requestWithURL:[NSURL URLWithString:argument]]];
  } else {
   NSURL *url=[NSURL fileURLWithPath:argument];
   [web loadFileURL:url allowingReadAccessToURL:[url URLByDeletingLastPathComponent]];
  }
  [NSApp run];
 }
}

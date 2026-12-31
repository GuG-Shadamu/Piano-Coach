// Reads the piano through Windows' own MIDI (needed for a piano paired over Bluetooth, which browsers do not see)
// and prints what happens, one line each: "on <name>", "off", "k <status> <note> <value>". serve.py reads these lines.
// It also plays: every line "<status> <note> <value>" on its input goes to the piano. "out 1" / "out 0" tells whether that is possible.
// Built with the compiler that comes with Windows; see build-link.cmd.
using System;using System.Collections.Generic;using System.Linq;using System.Threading;using System.Threading.Tasks;
using Windows.Devices.Bluetooth;using Windows.Devices.Enumeration;using Windows.Devices.Midi;
public static class PianoLink{
  static readonly object gate=new object();
  static void Out(string s){lock(gate){Console.Out.WriteLine(s);Console.Out.Flush();}}
  static void Note(string s){Console.Error.WriteLine(DateTime.Now.ToString("HH:mm:ss ")+s);}
  static Task<T> AsTask<T>(this Windows.Foundation.IAsyncOperation<T> op){var t=new TaskCompletionSource<T>();op.Completed=(o,s)=>{try{t.TrySetResult(o.GetResults());}catch(Exception e){t.TrySetException(e);}};return t.Task;}
  static T Get<T>(Windows.Foundation.IAsyncOperation<T> op,int sec){var t=op.AsTask();if(!t.Wait(sec*1000))throw new TimeoutException();return t.Result;}
  static void Heard(MidiInPort p,MidiMessageReceivedEventArgs a){
    var m=a.Message;
    if(m is MidiNoteOnMessage){heard=true;var n=(MidiNoteOnMessage)m;Out("k "+(144+n.Channel)+" "+n.Note+" "+n.Velocity);}
    else if(m is MidiNoteOffMessage){var n=(MidiNoteOffMessage)m;Out("k "+(128+n.Channel)+" "+n.Note+" 0");}
    else if(m is MidiControlChangeMessage){var c=(MidiControlChangeMessage)m;if(c.Controller==64)Out("k "+(176+c.Channel)+" 64 "+c.ControlValue);}}
  // A piano that was switched off and on again can look connected while its old port stays silent.
  // So its ports are opened anew when it comes back, and again after a while as long as nothing has been heard.
  static volatile bool back,heard;static readonly int[] again={0,6,15,30,60};
  static volatile IMidiOutPort speaker;static string speakerId;
  static void Send(int s,int n,int v){
    var p=speaker;if(p==null)return;byte c=(byte)(s&15);IMidiMessage m;
    if((s&240)==144&&v>0)m=new MidiNoteOnMessage(c,(byte)n,(byte)v);else if((s&240)==128||(s&240)==144)m=new MidiNoteOffMessage(c,(byte)n,0);
    else if((s&240)==176)m=new MidiControlChangeMessage(c,(byte)n,(byte)v);else return;
    try{p.SendMessage(m);}catch(Exception e){Console.Error.WriteLine(e.Message);}}
  static void Listen(){
    try{string l;while((l=Console.In.ReadLine())!=null){var w=l.Split(' ');int s,n,v;
      if(w.Length==3&&int.TryParse(w[0],out s)&&int.TryParse(w[1],out n)&&int.TryParse(w[2],out v)&&n>=0&&n<128&&v>=0&&v<128)Send(s,n,v);}
      Send(176,64,0);Send(176,123,0);Thread.Sleep(100);}catch{}
    System.Diagnostics.Process.GetCurrentProcess().Kill();}
  public static void Main(){
    // serve.py holds our input open; when it ends, so do we
    var th=new Thread(Listen);th.IsBackground=true;th.Start();
    var open=new Dictionary<string,MidiInPort>();var radio=new Dictionary<string,BluetoothLEDevice>();string said=null;int turn=again.Length;var since=System.Diagnostics.Stopwatch.StartNew();
    while(true){
      try{
        var ports=Get(DeviceInformation.FindAllAsync(MidiInPort.GetDeviceSelector()),15).Where(d=>d.IsEnabled).ToList();
        if(ports.Any(d=>d.Name.Contains("Bluetooth"))&&!radio.Values.Any(b=>ports.Any(d=>d.Name.StartsWith(b.Name))))
          foreach(var d in Get(DeviceInformation.FindAllAsync(BluetoothLEDevice.GetDeviceSelectorFromPairingState(true)),20))
            if(!radio.ContainsKey(d.Id)&&d.Name!=""&&ports.Any(q=>q.Name.StartsWith(d.Name))){var b=Get(BluetoothLEDevice.FromIdAsync(d.Id),15);if(b!=null){radio[d.Id]=b;b.ConnectionStatusChanged+=(x,y)=>{if(x.ConnectionStatus==BluetoothConnectionStatus.Connected)back=true;};}}
        if(back){back=false;if(turn>=again.Length||since.Elapsed.TotalSeconds>10){turn=0;heard=false;since.Restart();}}
        if(turn>0&&heard)turn=again.Length;
        bool anew=turn<again.Length&&since.Elapsed.TotalSeconds>=again[turn];if(anew)turn++;
        string now=null;
        foreach(var d in ports){
          var b=radio.Values.FirstOrDefault(x=>d.Name.StartsWith(x.Name));
          if(!open.ContainsKey(d.Id)){var p=Get(MidiInPort.FromIdAsync(d.Id),15);if(p==null)continue;p.MessageReceived+=Heard;open[d.Id]=p;}
          else if(anew&&b!=null&&b.ConnectionStatus==BluetoothConnectionStatus.Connected){ // the new one first, so that the connection is not dropped
            var p=Get(MidiInPort.FromIdAsync(d.Id),15);if(p!=null){var was=open[d.Id];was.MessageReceived-=Heard;p.MessageReceived+=Heard;open[d.Id]=p;was.Dispose();if(turn==1)speakerId="";Note("reopened");}}
          if(b==null||b.ConnectionStatus==BluetoothConnectionStatus.Connected)now=d.Name;}
        foreach(var k in open.Keys.Where(k=>!ports.Any(d=>d.Id==k)).ToList()){open[k].Dispose();open.Remove(k);}
        var outs=now==null?new List<DeviceInformation>():Get(DeviceInformation.FindAllAsync(MidiOutPort.GetDeviceSelector()),15).Where(d=>d.IsEnabled&&!d.Name.StartsWith("Microsoft GS")).ToList();
        var o=outs.FirstOrDefault(d=>d.Name.Split('(')[0]==now.Split('(')[0])??outs.FirstOrDefault();
        string oid=o==null?null:o.Id;
        if(oid!=speakerId||first){var old=speaker;speaker=null;if(old!=null)old.Dispose();if(oid!=null)speaker=Get(MidiOutPort.FromIdAsync(oid),15);speakerId=speaker==null?null:oid;Out("out "+(speaker==null?0:1));}
        if(now!=said||first){first=false;said=now;Out(now==null?"off":"on "+now);}
      }catch(Exception e){Console.Error.WriteLine(e.GetBaseException().Message);if(said!=null){said=null;Out("off");}}
      Thread.Sleep(2000);}}
  static bool first=true;
}
